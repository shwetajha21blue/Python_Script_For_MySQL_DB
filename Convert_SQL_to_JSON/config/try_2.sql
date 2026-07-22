CREATE DATABASE "try_2_database";

CREATE TABLE "users" (
    "user_id" VARCHAR(36) NOT NULL UNIQUE PRIMARY KEY,
    "first_name" TEXT,
    "last_name" TEXT,
    "email" TEXT NOT NULL UNIQUE,
    PRIMARY KEY ("user_id")
);

CREATE TABLE "orders" (
    "order_id" VARCHAR(36) NOT NULL UNIQUE PRIMARY KEY,
    "user_id" VARCHAR(36) NOT NULL,
    "order_date" DATE NOT NULL,
    "total_amount" DOUBLE PRECISION NOT NULL,
    PRIMARY KEY ("order_id")
);

CREATE TABLE IF NOT EXISTS "pytest_create_schema"."order_items" (
    "item_id" VARCHAR(36) NOT NULL UNIQUE,
    "order_id" VARCHAR(36) NOT NULL,
    "product_name" TEXT NOT NULL,
    "quantity" INTEGER NOT NULL,
    "price" DOUBLE PRECISION NOT NULL,
    PRIMARY KEY ("item_id")
);

ALTER TABLE "orders" ADD FOREIGN KEY ("user_id") REFERENCES "users" ("user_id") DEFERRABLE INITIALLY IMMEDIATE;
