import React, { useEffect, useState } from 'react';
import { TableRow, Table, TableBody, TableCell, Button, DataTableSkeleton } from '@carbon/react';
import { TrashCan } from '@carbon/icons-react';

const tip = 0.1; // 10%

const OrderList = ({ itemdetails, pricetotal, orderid, onRemove }) => {
    return (
        <div><Table className='foodmenu__table' size='md'>
            <TableBody>
                    {itemdetails.map((item, index) =>
                        <TableRow key={index} id={item.itemid}>
                        <TableCell className='menuitem__name'>{item.itemname}</TableCell>
                        <TableCell className='menuitem__name' align='right'>£{item.itemprice}</TableCell>
                        <TableCell className='menuitem__name' align='right'>
                            <Button renderIcon={TrashCan} size='sm' kind="tertiary" iconDescription="Remove" tooltipAlignment="end" onClick={() => onRemove(item.itemid, orderid)}>Remove</Button>
                            </TableCell>
                        </TableRow>
                        )
                    }
            </TableBody>
        </Table>
        <h2 className='current-order__price'>Order cost: £{(pricetotal * (1 + tip)).toFixed(2)}</h2>
        </div>
    );
};

const CurrentOrder = (props) => {

    const ordernumber = props.userSub;
    
    const [myOrder, setMyOrder] = useState({"itemdetails":[{"itemname":"Name"}],"pricetotal":20.00, });
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        const fetchdata = async () => {
            setIsLoading(true);
            try {
                const data = await fetch(props.orderapiurl + '/fullorder/' + ordernumber);
                const json = await data.json();
                setMyOrder(json);
            } catch (e) {
                console.error(e);
            } finally {
                setIsLoading(false);
            }
        };
        fetchdata();
        }, [props.render, props.userSub]);

    async function removeitem(itemid, orderid) {
        setIsLoading(true);
        try {
            const data = await fetch(props.orderapiurl + '/order/' + orderid + '/removeitem/' + itemid);
            await data.json();
        } catch (e) {
            console.error(e);
        }
        props.setRender(Date.now());
    }

    return (
    <div>
        <h1 className='current-order__heading'>Your order</h1>
        <p>This is the current contents of your order.</p>
        {isLoading ? (
            <DataTableSkeleton
                columnCount={3}
                rowCount={3}
                showHeader={false}
                showToolbar={false}
            />
        ) : (
            <OrderList itemdetails={myOrder.itemdetails} pricetotal={myOrder.pricetotal} orderid={myOrder.orderid} onRemove={removeitem}/>
        )}
        <p>A {tip*100}% tip has been added to your total price.</p>
    </div>)
};

export default CurrentOrder