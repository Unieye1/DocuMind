
const { Pool } = require("pg");

const useSSL =
  process.env.NODE_ENV === "production" ||
  process.env.DATABASE_SSL === "true";

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: useSSL
    ? { rejectUnauthorized: true }
    : false,
});

module.exports = pool;
