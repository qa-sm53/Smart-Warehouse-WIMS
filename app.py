import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import date
st.set_page_config(page_title='Smart Warehouse WIMS',page_icon='📦',layout='wide')
DB=Path(__file__).with_name('warehouse.db')
def connect():
    c=sqlite3.connect(DB); c.execute('PRAGMA foreign_keys=ON'); return c
with connect() as c:
    c.executescript(Path(__file__).with_name('schema.sql').read_text())
def query(sql,args=()):
    with connect() as c: return pd.read_sql_query(sql,c,params=args)
def write(sql,args):
    with connect() as c: c.execute(sql,args)
def options(table,key):
    return dict(query(f'SELECT {key},name FROM {table}').itertuples(index=False,name=None))
def pick(label,opts): return st.selectbox(label,list(opts),format_func=lambda k:opts[k])
profit='''SELECT p.name AS Product, SUM(s.quantity) AS Units, ROUND(SUM(s.quantity*(s.unit_price-s.unit_cost)),2) AS Profit FROM Sales_Orders s JOIN Products p USING(product_id) GROUP BY p.product_id,p.name ORDER BY Profit DESC'''
alerts='''SELECT p.name AS Product,w.name AS Warehouse,i.quantity AS Stock,i.reorder_level AS Threshold,2*i.reorder_level-i.quantity AS To_order,s.name AS Supplier,s.lead_time_days AS Lead_days FROM Inventory i JOIN Products p USING(product_id) JOIN Warehouses w USING(warehouse_id) JOIN Suppliers s USING(supplier_id) WHERE i.quantity<=i.reorder_level ORDER BY i.reorder_level-i.quantity DESC'''
st.title('📦 Smart Warehouse & Supply Chain')
st.caption('WIMS • Database Systems Project | Nabaa Haider · Nada Sahib · Fatima Hasanain | Dr. Abdullah Farhan')
page=st.sidebar.radio('Navigation',['Dashboard','Products','Warehouses & Suppliers','Customers','Inventory','Sales','SQL Analysis','Intelligent Decisions','Database Structure'])
products=options('Products','product_id'); warehouses=options('Warehouses','warehouse_id'); suppliers=options('Suppliers','supplier_id'); customers=options('Customers','customer_id')
if page=='Dashboard':
    a,b,d,e=st.columns(4); a.metric('Warehouses',len(warehouses)); b.metric('Products',len(products)); d.metric('Low stock alerts',len(query(alerts))); e.metric('Gross profit',f"${query(profit).Profit.sum():,.2f}")
    st.subheader('Profit by product'); st.bar_chart(query(profit).set_index('Product').Profit)
    st.subheader('Reorder alerts'); st.dataframe(query(alerts),hide_index=True)
elif page=='Products':
    st.dataframe(query('SELECT * FROM Products'),hide_index=True)
    with st.form('product'):
        name=st.text_input('Product name'); cat=st.text_input('Category'); supplier=pick('Supplier',suppliers); cost=st.number_input('Unit cost ($)',min_value=0.0); price=st.number_input('Unit price ($)',min_value=0.0)
        if st.form_submit_button('Add product'):
            if name.strip(): write('INSERT INTO Products(name,category,unit_cost,unit_price,supplier_id) VALUES(?,?,?,?,?)',(name,cat,cost,price,supplier)); st.rerun()
            else: st.error('Enter a name.')
elif page=='Warehouses & Suppliers':
    for table,fields in [('Warehouses',['name','city','capacity']),('Suppliers',['name','lead_time_days'])]:
        st.subheader(table); st.dataframe(query('SELECT * FROM '+table),hide_index=True)
        with st.form(table):
            vals=[st.number_input(f,min_value=0,step=1) if f in ['capacity','lead_time_days'] else st.text_input(f) for f in fields]
            if st.form_submit_button('Add '+table):
                if vals[0].strip(): write(f'INSERT INTO {table}({",".join(fields)}) VALUES({",".join("?" for _ in fields)})',vals); st.rerun()
                else: st.error('Enter a name.')
elif page=='Customers':
    st.dataframe(query('SELECT * FROM Customers'),hide_index=True)
    with st.form('customer'):
        name=st.text_input('Name'); city=st.text_input('City')
        if st.form_submit_button('Add customer'):
            if name.strip(): write('INSERT INTO Customers(name,city) VALUES(?,?)',(name,city)); st.rerun()
            else: st.error('Enter a name.')
elif page=='Inventory':
    st.dataframe(query('SELECT p.name AS Product,w.name AS Warehouse,i.quantity,i.reorder_level FROM Inventory i JOIN Products p USING(product_id) JOIN Warehouses w USING(warehouse_id)'),hide_index=True)
    with st.form('inventory'):
        p=pick('Product',products); w=pick('Warehouse',warehouses); qty=st.number_input('New total stock',min_value=0,step=1); level=st.number_input('Reorder level',min_value=0,value=20,step=1)
        if st.form_submit_button('Set stock'):
            write('INSERT INTO Inventory(product_id,warehouse_id,quantity,reorder_level) VALUES(?,?,?,?) ON CONFLICT(product_id,warehouse_id) DO UPDATE SET quantity=excluded.quantity,reorder_level=excluded.reorder_level',(p,w,qty,level)); st.rerun()
elif page=='Sales':
    with st.form('sale'):
        p=pick('Product',products); w=pick('Warehouse',warehouses); customer=pick('Customer',customers); qty=st.number_input('Quantity',min_value=1,step=1); day=st.date_input('Order date',date.today())
        if st.form_submit_button('Register sale'):
            try:
                with connect() as c:
                    c.execute('BEGIN IMMEDIATE'); r=c.execute('UPDATE Inventory SET quantity=quantity-? WHERE product_id=? AND warehouse_id=? AND quantity>=?',(qty,p,w,qty))
                    if r.rowcount!=1: raise ValueError('Insufficient stock.')
                    price,cost=c.execute('SELECT unit_price,unit_cost FROM Products WHERE product_id=?',(p,)).fetchone()
                    c.execute('INSERT INTO Sales_Orders(customer_id,product_id,warehouse_id,order_date,quantity,unit_price,unit_cost) VALUES(?,?,?,?,?,?,?)',(customer,p,w,str(day),qty,price,cost))
                st.success('Sale registered; inventory updated.')
            except ValueError as e: st.error(str(e))
    st.dataframe(query('SELECT * FROM Sales_Orders ORDER BY order_id DESC'),hide_index=True)
elif page=='SQL Analysis':
    for title,sql in [('Reorder alert',alerts),('Gross profit analysis',profit)]:
        st.subheader(title); st.code(sql,language='sql'); st.dataframe(query(sql),hide_index=True)
elif page=='Intelligent Decisions':
    st.subheader('Demand history'); data=query("SELECT substr(order_date,1,7) AS Month,p.name AS Product,SUM(quantity) AS Demand FROM Sales_Orders JOIN Products p USING(product_id) GROUP BY Month,p.product_id ORDER BY Month")
    st.dataframe(data,hide_index=True); st.caption('ARIMA/LSTM are proposed future extensions; the sample history is insufficient for a validated forecast.')
    st.subheader('Rule-based pricing demonstration'); p=pick('Product',products); turnover=st.number_input('Turnover (example input)',min_value=0.0,value=0.8); price,cost=query('SELECT unit_price,unit_cost FROM Products WHERE product_id=?',(p,)).iloc[0]; new=max(price*(1.05 if turnover>1 else 0.90 if turnover<0.5 else 1),cost*1.10); st.metric('Suggested price',f'${new:.2f}',f'${new-price:.2f}'); st.caption('Rule-based suggestion, not a trained AI model.')
    st.subheader('Shipping route cost'); st.dataframe(query('SELECT w.name AS Warehouse,c.name AS Customer,r.distance_km,r.cost_per_km FROM Shipping_Routes r JOIN Warehouses w USING(warehouse_id) JOIN Customers c USING(customer_id)'),hide_index=True); km=st.number_input('Distance (km)',min_value=0.0,value=350.0); units=st.number_input('Units shipped',min_value=1,value=5); rate=st.number_input('Cost per unit-km ($)',min_value=0.0,value=0.25); st.metric('Estimated shipping cost',f'${km*units*rate:,.2f}')
else:
    st.graphviz_chart('digraph { Suppliers -> Products; Products -> Inventory; Warehouses -> Inventory; Products -> Sales_Orders; Customers -> Sales_Orders; Warehouses -> Sales_Orders; Warehouses -> Shipping_Routes; Customers -> Shipping_Routes; }'); st.code(Path(__file__).with_name('schema.sql').read_text().split('-- SEED')[0],language='sql')
