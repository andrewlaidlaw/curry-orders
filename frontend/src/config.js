// Fetch config variables defined in window.*
const envSettings = window;

export const configuration = {
  // orderapiurl: envSettings.ORDERAPIURL,
  // menuapiurl: envSettings.MENUAPIURL
  orderapiurl: "http://localhost:8080/api",
  // menuapiurl: "https://localhost:7106/api/menu/"
  menuapiurl: "http://localhost:8081/api/menu"
}