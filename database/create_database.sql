-- Run as a MySQL administrator. Replace both passwords before executing.
CREATE DATABASE IF NOT EXISTS booknest_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Runtime account: data access only.
CREATE USER IF NOT EXISTS 'booknest_app'@'127.0.0.1'
  IDENTIFIED BY 'REPLACE_WITH_APP_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE
  ON booknest_db.* TO 'booknest_app'@'127.0.0.1';

-- Migration account: use only while creating/applying schema migrations.
CREATE USER IF NOT EXISTS 'booknest_migrator'@'127.0.0.1'
  IDENTIFIED BY 'REPLACE_WITH_MIGRATOR_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, DROP, REFERENCES
  ON booknest_db.* TO 'booknest_migrator'@'127.0.0.1';

FLUSH PRIVILEGES;
