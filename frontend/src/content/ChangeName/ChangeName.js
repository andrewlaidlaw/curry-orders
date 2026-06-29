import React, { useState } from 'react';
import { Grid, Column, Form, TextInput, Button } from '@carbon/react';

const ChangeNameform = (props) => {
  const [userName, setUserName] = useState(props.userName);

  const updateInputValue = (event) => {
    setUserName(event.target.value);
  };

  const changeUserName = async (event) => {
    event.preventDefault();
    try {
      const data = await fetch(props.orderapiurl + '/order/' + props.userSub + '/changename/' + userName);
      await data.json();
      props.setUserName(userName);
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <Form aria-label="Change Name Form">
      <TextInput id='username' className='order-page__sub-content' labelText='Your name' value={userName} onChange={updateInputValue} />
      <Button type="submit" className='order-page__sub-content' onClick={changeUserName}>
        Submit
      </Button>
    </Form>
  );
};



const ChangeName = (props) => {

  return (
    <Grid className="order-page" fullWidth>
      <Column lg={16} md={8} sm={4} className="order-page__banner">
        <h1 className='order-page__heading, order-page__content-panel'>Change Name</h1>
        <p>Update the name that is used against your order.</p>
      </Column>
      <Column lg={16} md={8} sm={4} className="order-page__r2">
        <Grid className="panels-group-content">
          <Column lg={16} md={8} sm={4} className="order-page__panel-content">
            <p>Choose your name here to update how you are seen to the world.</p>
            <ChangeNameform userName={props.userName} setUserName={props.setUserName} orderapiurl={props.orderapiurl} userSub={props.userSub} />
          </Column>
        </Grid>
      </Column>
    </Grid>
  );
};

export default ChangeName;