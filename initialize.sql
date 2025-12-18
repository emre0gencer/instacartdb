DROP DATABASE IF EXISTS project;
CREATE DATABASE project;

\c project;
\i create.sql;

\copy retailer FROM 'retailer.csv' DELIMITER ',' CSV HEADER;
\copy store FROM 'store.csv' DELIMITER ',' CSV HEADER;
\copy customer FROM 'customer.csv' DELIMITER ',' CSV HEADER;
\copy item FROM 'item.csv' DELIMITER ',' CSV HEADER;
\copy inventory FROM 'inventory.csv' DELIMITER ',' CSV HEADER;
\copy orders FROM 'orders.csv' DELIMITER ',' CSV HEADER;
\copy shopper FROM 'shopper.csv' DELIMITER ',' CSV HEADER;
\copy batch FROM 'batch.csv' DELIMITER ',' CSV HEADER;
\copy earnings FROM 'earnings.csv' DELIMITER ',' CSV HEADER;
\copy cart FROM 'cart.csv' DELIMITER ',' CSV HEADER;
\copy cartitem FROM 'cartitem.csv' DELIMITER ',' CSV HEADER;
\copy OrderItem FROM 'orderitem.csv' CSV HEADER;

CREATE OR REPLACE FUNCTION create_earning_on_completion()
RETURNS TRIGGER AS $$
DECLARE
    shopper INTEGER;
    new_earning_id INTEGER;
BEGIN
    IF NEW.order_status = 'completed' AND OLD.order_status <> 'completed' THEN
        
        SELECT shopper_id INTO shopper
        FROM Batch
        WHERE order_id = NEW.order_id;

        IF shopper IS NULL THEN
            RETURN NEW;
        END IF;

        SELECT COALESCE(MAX(earning_id), 0) + 1 INTO new_earning_id
        FROM Earnings;

        INSERT INTO Earnings(earning_id, shopper_id, order_id, base_pay, tip_pay, earning_month)
        VALUES (
            new_earning_id,
            shopper,
            NEW.order_id,
            NEW.total_base_cost,
            NEW.total_tip,
            TO_CHAR(NEW.order_date, 'YYYY-MM')
        );

    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
