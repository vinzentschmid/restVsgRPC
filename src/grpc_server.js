require('dotenv').config();
const path = require('path');
const grpc = require('@grpc/grpc-js');
const protoLoader = require('@grpc/proto-loader');
const mongoose = require('mongoose');

const PROTO_PATH = path.join(__dirname, '..', 'protos', 'items.proto');
const packageDef = protoLoader.loadSync(PROTO_PATH, { keepCase: true, longs: String, enums: String, defaults: true, oneofs: true });
const proto = grpc.loadPackageDefinition(packageDef).items;

const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/experimentdb';

// reuse the same Item schema as REST server
const itemSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: String,
  tags: [String],
  createdAt: { type: Date, default: Date.now }
});
const Item = mongoose.models.Item || mongoose.model('Item', itemSchema);

async function listItems(call, callback) {
  try {
    const docs = await Item.find();
    const items = docs.map(d => ({ id: d._id.toString(), name: d.name, description: d.description || '', tags: d.tags || [], createdAt: d.createdAt.toISOString() }));
    callback(null, { items });
  } catch (err) {
    callback(err);
  }
}

async function getItem(call, callback) {
  try {
    const id = call.request.id;
    const d = await Item.findById(id);
    if (!d) return callback({ code: grpc.status.NOT_FOUND, message: 'Not found' });
    callback(null, { id: d._id.toString(), name: d.name, description: d.description || '', tags: d.tags || [], createdAt: d.createdAt.toISOString() });
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}

async function createItem(call, callback) {
  try {
    const { name, description, tags } = call.request;
    const newItem = new Item({ name, description, tags });
    const saved = await newItem.save();
    callback(null, { id: saved._id.toString(), name: saved.name, description: saved.description || '', tags: saved.tags || [], createdAt: saved.createdAt.toISOString() });
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}

async function updateItem(call, callback) {
  try {
    const { id, name, description, tags } = call.request;
    const updated = await Item.findByIdAndUpdate(id, { name, description, tags }, { new: true, runValidators: true });
    if (!updated) return callback({ code: grpc.status.NOT_FOUND, message: 'Not found' });
    callback(null, { id: updated._id.toString(), name: updated.name, description: updated.description || '', tags: updated.tags || [], createdAt: updated.createdAt.toISOString() });
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}

async function deleteItem(call, callback) {
  try {
    const { id } = call.request;
    const del = await Item.findByIdAndDelete(id);
    if (!del) return callback({ code: grpc.status.NOT_FOUND, message: 'Not found' });
    callback(null, {});
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}

async function startServer() {
  await mongoose.connect(MONGO_URI);
  console.log('gRPC server connected to MongoDB');

  const server = new grpc.Server();
  server.addService(proto.ItemService.service, {
    ListItems: listItems,
    GetItem: getItem,
    CreateItem: createItem,
    UpdateItem: updateItem,
    DeleteItem: deleteItem
  });

  const addr = '0.0.0.0:50051';
  server.bindAsync(addr, grpc.ServerCredentials.createInsecure(), (err, port) => {
    if (err) throw err;
    server.start();
    console.log(`gRPC server running at ${addr}`);
  });
}

startServer().catch(err => {
  console.error('gRPC server error:', err);
  process.exit(1);
});
