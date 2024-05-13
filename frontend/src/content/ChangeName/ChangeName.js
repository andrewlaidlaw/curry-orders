import React, { Component } from 'react';
import { Grid, Column, Form, TextInput, Button } from '@carbon/react';

class ChangeNameform extends Component {
  constructor(props) {
    super(props);
    this.reset();
  }

  reset() {
    this.state = {
      userName: this.props.userName,
      setUserName: this.props.setUserName,
      orderapiurl: this.props.orderapiurl,
      userSub: this.props.userSub
    };
  }

  updateInputValue(event) {
    const value = event.target.value;
    this.setState({
      userName: value
    });
  }

  async changeUserName(event) {
    event.preventDefault();
    const newUserName = this.state.userName;
    console.log(this.state.orderapiurl + '/order/' + this.state.userSub + '/changename/' + newUserName);
    var data = await fetch(this.props.orderapiurl + '/order/' + this.props.userSub + '/changename/' + newUserName)
      .catch(console.error);
    let json = await data.json()
      .catch(console.error);
    console.log(json);
    this.props.setUserName(newUserName);
    
  }

  render(props) {
    return (
      <Form aria-label="Change Name Form">
        <TextInput id='username' className='order-page__sub-content' labelText='Your name' value={this.state.userName} onChange={evt => this.updateInputValue(evt)} />
        <Button type="submit" className='order-page__sub-content'  onClick={event => this.changeUserName(event)}>
          Submit
        </Button>
      </Form>
    )
  }

}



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