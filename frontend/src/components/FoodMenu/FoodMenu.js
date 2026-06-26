import React from 'react';
import { Grid, Column, Accordion, AccordionItem, AccordionSkeleton, TableBody, TableHeader, Table, TableHead, TableRow } from '@carbon/react';
import { useEffect, useState } from 'react';
import MenuItem from '../../components/MenuItem/MenuItem';

const FoodMenu = (props) => {

    const orderid = props.userSub;
    const menuapiurl = props.menuapiurl;

    const [menu, setMenu] = useState([]);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        const fetchdata = async () => {
            setIsLoading(true);
            var json = [];
            var data = await fetch(menuapiurl)
                .catch(console.error);
            json = await data.json()
                .catch(console.error);
            console.log(json);
            setMenu(json);
            setIsLoading(false);
        };
        fetchdata()
            .catch(console.error);

        }, [props.userSub]);

    return (
        <Grid>
            <Column lg={16} md={8} sm={4}>
                <h1 className='foodmenu__heading'>The Menu</h1>
                {isLoading ? (
                    <AccordionSkeleton count={4} />
                ) : (
                    <Accordion aria-label='Categories' className='foodmenu__accordion'>
                        {menu.map( entry =>
                            <FoodItemList name={entry.name} key={entry.id} id={entry.id} items={entry.items} orderid={orderid} setRender={props.setRender} orderapiurl={props.orderapiurl}/>
                            )}
                    </Accordion>
                )}
            </Column>
        </Grid>
    );
};

const FoodItemList = (props) => {
    return (
        <AccordionItem title={props.name} key={props.key} className='foodmenu__accordion'>
            <Table className='foodmenu__table' size='md'>
                <TableHead className='foodmenu__tablehead'>
                    <TableRow>
                        <TableHeader>Item</TableHeader>
                        <TableHeader>Price</TableHeader>
                        <TableHeader>Add to Order</TableHeader>
                    </TableRow>
                </TableHead>
                <TableBody>
                    {
                     props.items.map((item) =>
                         <MenuItem key={item.itemid} id={item.itemid} itemname={item.itemname} itemdescription={item.itemdescription} itemprice={item.itemprice} orderid={props.orderid} itemid={item.itemid} setRender={props.setRender} orderapiurl={props.orderapiurl}/>
                         )
                    }
                </TableBody>
            </Table>
        </AccordionItem>
    )
}

export default FoodMenu;
