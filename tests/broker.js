const aedes = require('aedes')();
const { createServer } = require('aedes-server-factory');
createServer(aedes, { ws: true }).listen(8888, () => console.log('ws broker on 8888'));
