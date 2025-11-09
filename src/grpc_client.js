require('dotenv').config();
const path = require('path');
const grpc = require('@grpc/grpc-js');
const protoLoader = require('@grpc/proto-loader');

const PROTO_PATH = path.join(__dirname, '..', 'protos', 'items.proto');
const packageDef = protoLoader.loadSync(PROTO_PATH, { keepCase: true, longs: String, enums: String, defaults: true, oneofs: true });
const proto = grpc.loadPackageDefinition(packageDef).items;

const client = new proto.ItemService('localhost:50051', grpc.credentials.createInsecure());

function list() {
  client.ListItems({}, (err, res) => {
    if (err) return console.error('List error:', err);
    console.log('Items:', JSON.stringify(res, null, 2));
  });
}

function create() {
  client.CreateItem({ name: 'GRPC Item', description: 'Created via gRPC', tags: ['grpc'] }, (err, res) => {
    if (err) return console.error('Create error:', err);
    console.log('Created:', res);
  });
}

function get(id) {
  client.GetItem({ id }, (err, res) => {
    if (err) return console.error('Get error:', err);
    console.log('Got:', res);
  });
}

function update(id) {
  client.UpdateItem({ id, name: 'Updated GRPC', description: 'Updated via gRPC', tags: ['grpc','updated'] }, (err, res) => {
    if (err) return console.error('Update error:', err);
    console.log('Updated:', res);
  });
}

function del(id) {
  client.DeleteItem({ id }, (err, res) => {
    if (err) return console.error('Delete error:', err);
    console.log('Deleted');
  });
}

// CLI helper
const cmd = process.argv[2];
const arg = process.argv[3];
if (cmd === 'list') list();
else if (cmd === 'create') create();
else if (cmd === 'get') get(arg);
else if (cmd === 'update') update(arg);
else if (cmd === 'delete') del(arg);
else console.log('Usage: node src/grpc_client.js [list|create|get|update|delete <id>]');
