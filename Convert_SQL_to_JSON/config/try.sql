CREATE DATABASE "try_database";

CREATE TABLE "USERS" (
  "USER_ID" varchar(36),
  "FIRST_NAME" string,
  "LAST_NAME" string,
  "DATE_OF_BIRTH" date,
  "PHONE_NUMBER" varchar(10),
  "Email" varchar(50),
  "SEX" string,
  "CREATED_AT" timestamp,
  "UPDATED_AT" timestamp,
  "IS_ACTIVE" boolean
);

CREATE TABLE "DOMAIN_CONFIG" (
  "DOMAIN_ID" varchar(36),
  "DOMAIN_CODE" string,
  "DOMAIN_NAME" string,
  "MEASURES" string,
  "PREDICTS" string,
  "DEFAULT_WEIGHT" decimal,
  "VERSION_NUMBER" string,
  "IS_ACTIVE" boolean,
  "EFFECTIVE_FROM" timestamp,
  "EFFECTIVE_TO" timestamp,
  "CREATED_AT" timestamp
);