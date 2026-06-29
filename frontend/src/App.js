import React from 'react';
import './App.scss';
import { Theme, Content, InlineNotification } from '@carbon/react';
import { Route, Switch, BrowserRouter } from 'react-router-dom';
import CurrentOrders from './content/CurrentOrders/CurrentOrders';
import OrderPage from './content/OrderPage/OrderPage';
import CurryHeader from './components/CurryHeader/CurryHeader';
import LoginPage from './content/LoginPage/LoginPage';
import AppID from 'ibmcloud-appid-js';
import ChangeName from './content/ChangeName/ChangeName.js';

function App() {

  const orderapiurl = process.env.REACT_APP_ORDER_API;
  const menuapiurl = process.env.REACT_APP_MENU_API;
  const appIDclientID = process.env.REACT_APP_CLIENTID;
  const appIDendpoint = process.env.REACT_APP_ENDPOINT;

  const appID = React.useMemo(() => {
    return new AppID()
  }, [])

  const [errorState, setErrorState] = React.useState(false);
  const [errorMessage, setErrorMessage] = React.useState('');
  React.useEffect(() => {
    (async () => {
      try {
        await appID.init({
          clientId: appIDclientID,
          discoveryEndpoint: appIDendpoint
        });
      } catch (e) {
        setErrorState(true);
        setErrorMessage(e.message);
      }
    })();
  }, [appID]);

  const [welcomeDisplayState, setWelcomeDisplayState] = React.useState(false);
  const [loginButtonDisplayState, setLoginButtonDisplayState] = React.useState(true);
  const [userName, setUserName] = React.useState('');
  const [userSub, setUserSub] = React.useState('');
  const [orderExists, setOrderExists] = React.useState(false);

  const loginAction = async () => {
    let orderid = '';
    let name = '';
    try {
      const tokens = await appID.signin();
      setErrorState(false);
      setLoginButtonDisplayState(false);
      setWelcomeDisplayState(true);
      setUserName(tokens.idTokenPayload.name);
      setUserSub(tokens.idTokenPayload.sub);
      orderid = tokens.idTokenPayload.sub;
      name = tokens.idTokenPayload.name;
    } catch (e) {
      setErrorState(true);
      setErrorMessage(e.message);
    } finally {
      await orderExistCheck(orderid, name);
    }
  };

  const orderExistCheck = async (userSub, userName) => {
    try {
      const data = await fetch(orderapiurl + '/order/findorder/byid/' + userSub);
      const json = await data.json();
      if (json.notfound) {
        await fetch(orderapiurl + '/order/neworder/' + userSub + '/' + userName);
      } else {
        setUserName(json.name);
      }
      setOrderExists(true);
    } catch (e) {
      setErrorState(true);
      setErrorMessage(e.message);
    }
  }

  return (
    <BrowserRouter>
      <Theme theme='g100'>
        <CurryHeader userName={userName} loggedin={welcomeDisplayState}/>
      </Theme>
      <Content>
        <Switch>
          {welcomeDisplayState && <Route exact path="/" render={(props) => <OrderPage userName={userName} userSub={userSub} isAuthed={true} menuapiurl={menuapiurl} orderapiurl={orderapiurl} />} />}
          {welcomeDisplayState && <Route path="/current" render={(props) => <CurrentOrders userName={userName} isAuthed={true} orderapiurl={orderapiurl} />} />}
          {welcomeDisplayState && <Route path="/changename" render={(props) => <ChangeName userName={userName} setUserName={setUserName} userSub={userSub} isAuthed={true} orderapiurl={orderapiurl} />} />}
          {loginButtonDisplayState && <Route path="/" render={(props) => <LoginPage loginAction={loginAction} />} />}
        </Switch>
        {errorState && <InlineNotification caption={errorMessage} hideCloseButton kind='error' title='Error' />}
      </Content>
    </BrowserRouter>
  );
}

export default App;