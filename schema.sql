CREATE TABLE IF NOT EXISTS Suppliers(supplier_id INTEGER PRIMARY KEY,name TEXT NOT NULL,lead_time_days INTEGER CHECK(lead_time_days>=0));
CREATE TABLE IF NOT EXISTS Warehouses(warehouse_id INTEGER PRIMARY KEY,name TEXT NOT NULL,city TEXT,capacity INTEGER CHECK(capacity>=0));
CREATE TABLE IF NOT EXISTS Customers(customer_id INTEGER PRIMARY KEY,name TEXT NOT NULL,city TEXT);
CREATE TABLE IF NOT EXISTS Products(product_id INTEGER PRIMARY KEY,name TEXT NOT NULL,category TEXT,unit_cost REAL NOT NULL CHECK(unit_cost>=0),unit_price REAL NOT NULL CHECK(unit_price>=0),supplier_id INTEGER NOT NULL REFERENCES Suppliers);
CREATE TABLE IF NOT EXISTS Inventory(inventory_id INTEGER PRIMARY KEY,product_id INTEGER NOT NULL REFERENCES Products,warehouse_id INTEGER NOT NULL REFERENCES Warehouses,quantity INTEGER NOT NULL CHECK(quantity>=0),reorder_level INTEGER NOT NULL CHECK(reorder_level>=0),UNIQUE(product_id,warehouse_id));
CREATE TABLE IF NOT EXISTS Sales_Orders(order_id INTEGER PRIMARY KEY,customer_id INTEGER NOT NULL REFERENCES Customers,product_id INTEGER NOT NULL REFERENCES Products,warehouse_id INTEGER NOT NULL REFERENCES Warehouses,order_date TEXT NOT NULL,quantity INTEGER NOT NULL CHECK(quantity>0),unit_price REAL NOT NULL,unit_cost REAL NOT NULL);
CREATE TABLE IF NOT EXISTS Shipping_Routes(warehouse_id INTEGER REFERENCES Warehouses,customer_id INTEGER REFERENCES Customers,distance_km REAL CHECK(distance_km>=0),cost_per_km REAL CHECK(cost_per_km>=0),PRIMARY KEY(warehouse_id,customer_id));
-- SEED
INSERT OR IGNORE INTO Suppliers VALUES(1,'Tigris Supplies',5),(2,'Euphrates Trading',9);
INSERT OR IGNORE INTO Warehouses VALUES(1,'Baghdad Hub','Baghdad',5000),(2,'Basra Depot','Basra',3000),(3,'Erbil Center','Erbil',2500);
INSERT OR IGNORE INTO Customers VALUES(1,'Al-Noor Stores','Baghdad'),(2,'Basra Mart','Basra'),(3,'Erbil Retail','Erbil');
INSERT OR IGNORE INTO Products VALUES(1,'Laptop Pro','Electronics',520,690,1),(2,'Router AX','Electronics',45,79,1),(3,'Office Chair','Furniture',70,120,2),(4,'LED Lamp','Lighting',8,19,2);
INSERT OR IGNORE INTO Inventory VALUES(1,1,1,12,20),(2,2,3,30,40),(3,3,2,18,25),(4,4,1,150,20);
INSERT OR IGNORE INTO Sales_Orders VALUES(1,1,1,1,'2026-11-01',5,690,520),(2,3,2,3,'2026-11-02',85,79,45),(3,2,3,2,'2026-11-03',24,120,70),(4,1,4,1,'2026-11-04',120,19,8);
INSERT OR IGNORE INTO Shipping_Routes VALUES(1,3,350,0.25);
