\c project;

\echo '=============================================='
\echo 'Showing contents of Retailer (retailers on platform)'
\echo '=============================================='
SELECT * FROM Retailer;

\echo '=============================================='
\echo 'Showing contents of Store (all store locations)'
\echo '=============================================='
SELECT * FROM Store;

\echo '=============================================='
\echo 'Showing contents of Customer'
\echo '=============================================='
SELECT * FROM Customer;

\echo '=============================================='
\echo 'Showing contents of Item'
\echo '=============================================='
SELECT * FROM Item;

\echo '=============================================='
\echo 'Showing contents of Inventory (store-level item availability)'
\echo '=============================================='
SELECT * FROM Inventory;

\echo '=============================================='
\echo 'Showing contents of Orders'
\echo '=============================================='
SELECT * FROM Orders;

\echo '=============================================='
\echo 'Showing contents of Shopper'
\echo '=============================================='
SELECT * FROM Shopper;

\echo '=============================================='
\echo 'Showing contents of Batch (available + assigned batches)'
\echo '=============================================='
SELECT * FROM Batch;

\echo '=============================================='
\echo 'Showing contents of Earnings (generated via trigger)'
\echo '=============================================='
SELECT * FROM Earnings;

\echo '=============================================='
\echo 'Showing contents of Cart'
\echo '=============================================='
SELECT * FROM Cart;

\echo '=============================================='
\echo 'Showing contents of CartItem'
\echo '=============================================='
SELECT * FROM CartItem;

\echo '=============================================='
\echo '*** END OF DATABASE STATE ***'
\echo '=============================================='