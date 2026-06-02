# 1. "Total Suppliers: 
SELECT COUNT(*) AS count FROM suppliers;

# 2. Total Products : 
SELECT COUNT(*) AS count FROM products;

# 3 Total Categories Dealing:
SELECT COUNT(DISTINCT category) AS count FROM products;

# 4. Total Sale Value (Last 3 Months):
SELECT ROUND(SUM(ABS(se.change_quantity) * p.price), 2) AS total_sales
FROM stock_entries se
JOIN products p ON se.product_id = p.product_id
WHERE se.change_type = 'Sale'
AND se.entry_date >= (
SELECT MAX(entry_date) - INTERVAL '3 months' FROM stock_entries);

# 6. Below Reorder & No Pending Reorders:
SELECT COUNT(*) AS below_reorder
FROM products p
WHERE p.stock_quantity < p.reorder_level
AND p.product_id NOT IN (
SELECT DISTINCT product_id FROM reorders WHERE status = 'Pending');

# 7 Product with their suppliers and current stock:
select p.product_name, s.supplier_name, p.stock_quantity, p.reorder_level from
products p join suppliers s on p.supplier_id = s.supplier_id
order by p.product_name;

-- 9 Product needing reorder
select product_id ,product_name, stock_quantity, reorder_level  from products where stock_quantity<reorder_level

# 10. Add new product to the database
# change in product table, shipment table, restock table

# DROP PROCEDURE AddNewProductManualID;

# 11. Finding product history (shipment, sale, purchase)
create or replace view product_inventory_history as 
select a.product_id,
a.record_type,
a.record_date,
a.Quantity,
a.change_type,
p.supplier_id
from
(select product_id,
'Shipment' as record_type,
shipment_date as record_date,
quantity_received as Quantity,
null as change_type from shipments

union all

select product_id,
'stock_entry' as record_type,
entry_date as record_date,
change_quantity as quantity,
change_type
from stock_entries) a join products p on
p.product_id = a.product_id

CREATE OR REPLACE PROCEDURE AddNewProductManualID(
    p_name VARCHAR(255),
    p_category VARCHAR(100),
    p_price DECIMAL(10,2),
    p_stock INT,
    p_reorder INT,
    p_supplier INT
)
select * from 
product_inventory_history
where product_id= 123
order by record_date desc

# 12 Place reorder
insert into reorders(reorder_id, product_id, reorder_quantity, reorder_date, status)
select max(reorder_id)+1, 101, 200, current_date, 'ordered' from reorders;

select * from reorders order by reorder_id desc;
select * from reorders where product_id = 101 order by reorder_id;

select * from products where product_name = 'Ability Snack';

# 13 Receive orders

CREATE OR REPLACE PROCEDURE MarkReorderAsReceived(IN in_reorder_id INT)
LANGUAGE plpgsql
AS $$
DECLARE
    prod_id INT;
    qty INT;
    sup_id INT;
BEGIN

    -- Get product and quantity from reorder
    SELECT product_id, reorder_quantity
    INTO prod_id, qty
    FROM reorders
    WHERE reorder_id = in_reorder_id;

    -- Get supplier for the product
    SELECT supplier_id
    INTO sup_id
    FROM products
    WHERE product_id = prod_id;

    -- Mark reorder as received
    UPDATE reorders
    SET status = 'Received'
    WHERE reorder_id = in_reorder_id;

    -- Update inventory stock
    UPDATE products
    SET stock_quantity = stock_quantity + qty
    WHERE product_id = prod_id;

    -- Create shipment record
    INSERT INTO shipments (
        product_id,
        supplier_id,
        quantity_received,
        shipment_date
    )
    VALUES (
        prod_id,
        sup_id,
        qty,
        CURRENT_DATE
    );

    -- Create stock entry record
    INSERT INTO stock_entries (
        product_id,
        change_quantity,
        change_type,
        entry_date
    )
    VALUES (
        prod_id,
        qty,
        'Restock',
        CURRENT_DATE
    );

END;
$$;

call MarkReorderAsReceived(2)
select * from reorders where reorder_id = 2;


LANGUAGE plpgsql
AS $$
DECLARE
    new_prod_id INT;
    new_shipment_id INT;
    new_entry_id INT;
BEGIN
    -- Generate product id and insert into products
    SELECT COALESCE(MAX(product_id), 0) + 1 INTO new_prod_id FROM products;
    INSERT INTO products(product_id, product_name, category, price, stock_quantity, reorder_level, supplier_id)
    VALUES(new_prod_id, p_name, p_category, p_price, p_stock, p_reorder, p_supplier);

    -- Generate shipment id and insert into shipments
    SELECT COALESCE(MAX(shipment_id), 0) + 1 INTO new_shipment_id FROM shipments;
    INSERT INTO shipments(shipment_id, product_id, supplier_id, quantity_received, shipment_date)
    VALUES(new_shipment_id, new_prod_id, p_supplier, p_stock, CURRENT_DATE);

    -- Generate entry id and insert into stock_entries
    SELECT COALESCE(MAX(entry_id), 0) + 1 INTO new_entry_id FROM stock_entries;
    INSERT INTO stock_entries(entry_id, product_id, change_quantity, change_type, entry_date)
    VALUES(new_entry_id, new_prod_id, p_stock, 'Restock', CURRENT_DATE);
END;
$$;

-- Call the procedure
CALL AddNewProductManualID('Smart Watch', 'Electronics', 99.99, 100, 25, 5);

select * from products where product_name = 'Smart Watch'
select * from shipments where product_id = 201
select * from stock_entries where product_id = 201

select * from reorders;