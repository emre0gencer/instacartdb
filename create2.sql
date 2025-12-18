-- ================================================================
-- FULL PROJECT SCHEMA SUPPORTING US1–US10
-- ================================================================
-- ===========================
-- Retailer (US7, US8, US9)
-- ===========================
CREATE TABLE Retailer (
    retailer_id INT NOT NULL,
    retailer_name TEXT NOT NULL,
    contact_info TEXT,
    CONSTRAINT Retailer_pk PRIMARY KEY (retailer_id)
);

-- ===========================
-- Store (US1, US7, US8, US9)
-- ===========================
CREATE TABLE Store (
    store_id INT NOT NULL,
    retailer_id INT NOT NULL,
    store_name TEXT NOT NULL,
    address TEXT NOT NULL,
    open_hours TEXT NOT NULL,
    contact_info TEXT NOT NULL,
    CONSTRAINT Store_pk PRIMARY KEY (store_id)
);

ALTER TABLE Store
    ADD CONSTRAINT Store_Retailer
    FOREIGN KEY (retailer_id)
    REFERENCES Retailer (retailer_id);

-- ===========================
-- Customer (US1, US2, US3, US10)
-- ===========================
CREATE TABLE Customer (
    customer_id INT NOT NULL,
    customer_name TEXT NOT NULL,
    contact_info TEXT NOT NULL,
    CONSTRAINT Customer_pk PRIMARY KEY (customer_id)
);

-- ===========================
-- Item (US1)
-- ===========================
CREATE TABLE Item (
    item_id INT NOT NULL,
    item_name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    base_price INT NOT NULL,
    CONSTRAINT Item_pk PRIMARY KEY (item_id)
);

-- ===========================
-- Inventory (US1)
-- ===========================
CREATE TABLE Inventory (
    store_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity_available INT NOT NULL,
    date_updated DATE NOT NULL,
    price INT NOT NULL,
    CONSTRAINT Inventory_pk PRIMARY KEY (store_id, item_id)
);

ALTER TABLE Inventory
    ADD CONSTRAINT Inventory_Item
    FOREIGN KEY (item_id)
    REFERENCES Item (item_id);

ALTER TABLE Inventory
    ADD CONSTRAINT Inventory_Store
    FOREIGN KEY (store_id)
    REFERENCES Store (store_id);

-- ===========================
-- Orders (US2, US3, US5, US6, US8)
-- ===========================
CREATE TABLE Orders (
    order_id INT NOT NULL,
    customer_id INT NOT NULL,
    store_id INT NOT NULL,
    delivery_address TEXT NOT NULL,
    order_status TEXT NOT NULL,
    order_date DATE NOT NULL,
    fulfillment_time INT, -- minutes, supports US8 analytics
    total_base_cost INT,
    total_tip INT,
    CONSTRAINT Orders_pk PRIMARY KEY (order_id)
);

ALTER TABLE Orders
    ADD CONSTRAINT Orders_Customer
    FOREIGN KEY (customer_id)
    REFERENCES Customer (customer_id);

ALTER TABLE Orders
    ADD CONSTRAINT Orders_Store
    FOREIGN KEY (store_id)
    REFERENCES Store (store_id);

ALTER TABLE Orders
    ADD COLUMN order_type TEXT;  -- e.g., 'delivery', 'pickup'

-- ===========================
-- Shopper (US4, US5, US6)
-- ===========================
CREATE TABLE Shopper (
    shopper_id INT NOT NULL,
    shopper_name TEXT NOT NULL,
    status TEXT NOT NULL, -- Available / Offline
    contact_info TEXT,
    CONSTRAINT Shopper_pk PRIMARY KEY (shopper_id)
);

-- ===========================
-- Batch (US5)
-- ===========================
CREATE TABLE Batch (
    batch_id INT NOT NULL,
    order_id INT NOT NULL,
    shopper_id INT, -- NULL means not yet accepted
    estimated_payout INT NOT NULL,
    distance INT NOT NULL,
    CONSTRAINT Batch_pk PRIMARY KEY (batch_id)
);

ALTER TABLE Batch
    ADD CONSTRAINT Batch_Order
    FOREIGN KEY (order_id)
    REFERENCES Orders (order_id);

ALTER TABLE Batch
    ADD CONSTRAINT Batch_Shopper
    FOREIGN KEY (shopper_id)
    REFERENCES Shopper (shopper_id);

-- ===========================
-- Earnings (US6)
-- ===========================
CREATE TABLE Earnings (
    earning_id INT NOT NULL,
    shopper_id INT NOT NULL,
    order_id INT NOT NULL,
    base_pay INT NOT NULL,
    tip_pay INT NOT NULL,
    earning_month TEXT NOT NULL,
    CONSTRAINT Earnings_pk PRIMARY KEY (earning_id)
);

ALTER TABLE Earnings
    ADD CONSTRAINT Earnings_Shopper
    FOREIGN KEY (shopper_id)
    REFERENCES Shopper (shopper_id);

ALTER TABLE Earnings
    ADD CONSTRAINT Earnings_Order
    FOREIGN KEY (order_id)
    REFERENCES Orders (order_id);

-- ===========================
-- Cart (US1, US10)
-- ===========================
CREATE TABLE Cart (
    cart_id INT NOT NULL,
    customer_id INT NOT NULL,
    is_active BOOLEAN NOT NULL,
    CONSTRAINT Cart_pk PRIMARY KEY (cart_id)
);

ALTER TABLE Cart
    ADD CONSTRAINT Cart_Customer
    FOREIGN KEY (customer_id)
    REFERENCES Customer (customer_id);

-- ===========================
-- CartItem (US10)
-- ===========================
CREATE TABLE CartItem (
    cart_id INT NOT NULL,
    item_id INT NOT NULL,
    store_id INT NOT NULL,
    quantity INT NOT NULL,
    CONSTRAINT CartItem_pk PRIMARY KEY (cart_id, item_id, store_id)
);

ALTER TABLE CartItem
    ADD CONSTRAINT CartItem_Cart
    FOREIGN KEY (cart_id)
    REFERENCES Cart (cart_id);

ALTER TABLE CartItem
    ADD CONSTRAINT CartItem_Item
    FOREIGN KEY (item_id)
    REFERENCES Item (item_id);

ALTER TABLE CartItem
    ADD CONSTRAINT CartItem_Store
    FOREIGN KEY (store_id)
    REFERENCES Store (store_id);

CREATE TABLE OrderItem (
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL,
    final_price INT NOT NULL,  -- price paid at purchase time
    CONSTRAINT OrderItem_pk PRIMARY KEY (order_id, item_id)
);

ALTER TABLE OrderItem
    ADD CONSTRAINT OrderItem_Order
    FOREIGN KEY (order_id)
    REFERENCES Orders (order_id);

ALTER TABLE OrderItem
    ADD CONSTRAINT OrderItem_Item
    FOREIGN KEY (item_id)
    REFERENCES Item (item_id);

-----------------------------------------------------------------------
-- TRIGGER FUNCTION: Create Earnings When Order Becomes Completed
-----------------------------------------------------------------------

CREATE OR REPLACE FUNCTION create_earning_on_completion()
RETURNS TRIGGER AS $$
DECLARE
    shopper INTEGER;
    new_earning_id INTEGER;
BEGIN
    -- Only fire when order transitions into 'completed'
    IF NEW.order_status = 'completed' AND OLD.order_status <> 'completed' THEN
        
        -- Get the shopper assigned to this order via Batch
        SELECT shopper_id INTO shopper
        FROM Batch
        WHERE order_id = NEW.order_id;

        -- If no shopper assigned, do nothing
        IF shopper IS NULL THEN
            RETURN NEW;
        END IF;

        -- Generate a new earning_id
        SELECT COALESCE(MAX(earning_id), 0) + 1 INTO new_earning_id
        FROM Earnings;

        -- Insert the earnings record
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

-----------------------------------------------------------------------
-- TRIGGER: Calls the above function on each Orders UPDATE
-----------------------------------------------------------------------

CREATE TRIGGER trg_create_earning_on_completion
AFTER UPDATE ON Orders
FOR EACH ROW
EXECUTE FUNCTION create_earning_on_completion();

CREATE OR REPLACE FUNCTION prevent_negative_inventory()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.quantity_available < 0 THEN
        RAISE EXCEPTION 'Inventory cannot go negative. Attempted value: %', NEW.quantity_available;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_no_negative_inventory
BEFORE UPDATE ON Inventory
FOR EACH ROW
EXECUTE FUNCTION prevent_negative_inventory();

CREATE OR REPLACE FUNCTION reduce_inventory_on_orderitem()
RETURNS TRIGGER AS $$
BEGIN
    -- Reduce stock by the quantity ordered
    UPDATE Inventory
    SET quantity_available = quantity_available - NEW.quantity
    WHERE store_id = NEW.store_id
      AND item_id = NEW.item_id;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_reduce_inventory_on_orderitem
AFTER INSERT ON OrderItem
FOR EACH ROW
EXECUTE FUNCTION reduce_inventory_on_orderitem();


-- END OF FILE
