require('dotenv').config();
const mongoose = require('mongoose');

// Definiere Schema direkt hier, um keine Express-Server zu starten
const itemSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: { type: String },
  tags: [String]
}, { timestamps: true });

const Item = mongoose.model('Item', itemSchema);

const mongoose = require('mongoose');
const { faker } = require('@faker-js/faker');

const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/items_db';
const TOTAL_ITEMS = 100000;  // 100k items für realistische Datenbank
const BATCH_SIZE = 10000;  // Größere Batches für 100k

// Hilfsfunktion für Zufallsdaten
function generateRandomItem(index) {
  const names = ['Alpha', 'Beta', 'Gamma', 'Delta', 'Epsilon', 'Zeta', 'Eta', 'Theta', 'Iota', 'Kappa'];
  const adjectives = ['Quick', 'Lazy', 'Smart', 'Fast', 'Slow', 'Big', 'Small', 'Bright', 'Dark', 'Light'];
  const tags = ['a', 'b', 'c', 'd', 'alpha', 'beta', 'gamma', 'delta', 'test', 'prod', 'dev'];
  
  const name = `${adjectives[index % adjectives.length]} ${names[index % names.length]} ${index}`;
  const description = `Item number ${index} - ${adjectives[(index * 7) % adjectives.length]} description`;
  const itemTags = [
    tags[index % tags.length],
    tags[(index * 3) % tags.length],
    tags[(index * 5) % tags.length]
  ];
  
  return { name, description, tags: itemTags };
}

async function seed() {
  await mongoose.connect(MONGO_URI);
  console.log('Connected to DB for seeding');
  console.log(`Ziel: ${TOTAL_ITEMS.toLocaleString()} Datensätze in Batches von ${BATCH_SIZE.toLocaleString()}`);

  await Item.deleteMany({});
  console.log('Alte Daten gelöscht');

  let totalInserted = 0;
  const startTime = Date.now();

  for (let i = 0; i < TOTAL_ITEMS; i += BATCH_SIZE) {
    const batch = [];
    const batchEnd = Math.min(i + BATCH_SIZE, TOTAL_ITEMS);
    
    for (let j = i; j < batchEnd; j++) {
      batch.push(generateRandomItem(j));
    }
    
    await Item.insertMany(batch);
    totalInserted += batch.length;
    
    const progress = ((totalInserted / TOTAL_ITEMS) * 100).toFixed(1);
    const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
    console.log(`✓ ${totalInserted.toLocaleString()} / ${TOTAL_ITEMS.toLocaleString()} (${progress}%) - ${elapsed}s`);
  }

  const totalTime = ((Date.now() - startTime) / 1000).toFixed(2);
  console.log(`\n✅ Erfolgreich ${totalInserted.toLocaleString()} Datensätze erstellt in ${totalTime}s`);
  
  await mongoose.disconnect();
}

seed().catch(err => {
  console.error('Seeding error', err);
  process.exit(1);
});
