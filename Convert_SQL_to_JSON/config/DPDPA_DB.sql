CREATE TYPE "organization_status_enum" AS ENUM (
  'ACTIVE',
  'SUSPENDED',
  'INACTIVE'
);

CREATE TYPE "license_status_enum" AS ENUM (
  'ACTIVE',
  'EXPIRED',
  'SUSPENDED',
  'REVOKED'
);

CREATE TYPE "application_subscription_status_enum" AS ENUM (
  'ACTIVE',
  'EXPIRED',
  'SUSPENDED',
  'CANCELLED'
);

CREATE TYPE "individual_status_enum" AS ENUM (
  'ACTIVE',
  'INACTIVE'
);

CREATE TYPE "consent_status_enum" AS ENUM (
  'ACTIVE',
  'SUPERSEDED',
  'REVOKED'
);

CREATE TYPE "notification_event_type_enum" AS ENUM (
  'CONSENT_CREATED',
  'CONSENT_UPDATED',
  'CONSENT_REVOKED',
  'CONSENT_EXPIRED',
  'INDIVIDUAL_CREATED',
  'INDIVIDUAL_UPDATED',
  'ORG_ONBOARDED',
  'USER_LOGIN',
  'USER_LOGOUT',
  'PASSWORD_RESET_REQUESTED',
  'PASSWORD_RESET_COMPLETED',
  'API_KEY_VALIDATION_FAILED',
  'INDIVIDUAL_LOGIN',
  'INDIVIDUAL_LOGOUT',
  'INDIVIDUAL_PASSWORD_RESET_REQUESTED',
  'INDIVIDUAL_PASSWORD_RESET_COMPLETED',
  'INDIVIDUAL_SELF_SERVICE_ACTIVATED'
);

CREATE TYPE "notification_channel_enum" AS ENUM (
  'EMAIL',
  'SMS',
  'WHATSAPP',
  'PUSH',
  'IN_APP'
);

CREATE TYPE "notification_status_enum" AS ENUM (
  'PENDING',
  'SENT',
  'FAILED',
  'RETRYING',
  'CANCELLED'
);

CREATE TYPE "api_log_http_method_enum" AS ENUM (
  'GET',
  'POST',
  'PUT',
  'PATCH',
  'DELETE'
);

CREATE TYPE "event_log_event_type_enum" AS ENUM (
  'CONSENT_CREATED',
  'CONSENT_UPDATED',
  'CONSENT_REVOKED',
  'CONSENT_EXPIRED',
  'INDIVIDUAL_CREATED',
  'INDIVIDUAL_UPDATED',
  'TEMPLATE_PUBLISHED',
  'ORG_ONBOARDED',
  'USER_LOGIN',
  'USER_LOGOUT',
  'PASSWORD_RESET_REQUESTED',
  'PASSWORD_RESET_COMPLETED',
  'API_KEY_VALIDATION_FAILED',
  'INDIVIDUAL_LOGIN',
  'INDIVIDUAL_LOGOUT',
  'INDIVIDUAL_PASSWORD_RESET_REQUESTED',
  'INDIVIDUAL_PASSWORD_RESET_COMPLETED',
  'INDIVIDUAL_SELF_SERVICE_ACTIVATED'
);

CREATE TYPE "api_key_validation_log_key_type_enum" AS ENUM (
  'ORGANIZATION',
  'LICENSE',
  'APP',
  'SUBSCRIPTION'
);

CREATE TABLE "organization" (
  "org_id" varchar(36) PRIMARY KEY,
  "name" varchar(200) NOT NULL,
  "organization_key" varchar(255) UNIQUE NOT NULL,
  "contact_email" varchar(254) UNIQUE NOT NULL,
  "status" organization_status_enum NOT NULL DEFAULT 'ACTIVE',
  "default_retention_years" int NOT NULL DEFAULT 7,
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "license" (
  "license_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36) NOT NULL,
  "license_key" varchar(255) UNIQUE NOT NULL,
  "license_type" varchar(100) NOT NULL DEFAULT 'STANDARD',
  "status" license_status_enum NOT NULL DEFAULT 'ACTIVE',
  "issued_at" timestamp NOT NULL,
  "expires_at" timestamp,
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "application" (
  "app_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36) NOT NULL,
  "name" varchar(200) NOT NULL,
  "app_key" varchar(255) UNIQUE NOT NULL,
  "application_url" varchar(500),
  "subscripiton_key" varchar(255) UNIQUE NOT NULL,
  "subscription_status" application_subscription_status_enum NOT NULL DEFAULT 'ACTIVE',
  "subscription_starts_at" timestamp NOT NULL,
  "subscription_ends_at" timestamp,
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "individual" (
  "individual_id" varchar(36) UNIQUE NOT NULL,
  "org_id" varchar(36) NOT NULL,
  "email" varchar(254) PRIMARY KEY,
  "phone" varchar(20),
  "first_name" varchar(100),
  "last_name" varchar(200),
  "password_hash" varchar(255),
  "email_verified" boolean NOT NULL DEFAULT false,
  "phone_verified" boolean NOT NULL DEFAULT false,
  "failed_login_attempts" int NOT NULL DEFAULT 0,
  "locked_until" timestamp,
  "last_login_at" timestamp,
  "status" individual_status_enum NOT NULL DEFAULT 'ACTIVE',
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "consent" (
  "consent_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36) NOT NULL,
  "application_id" varchar(36) NOT NULL,
  "individual_id" varchar(36) NOT NULL,
  "consent_hash" varchar(256) NOT NULL,
  "status" consent_status_enum NOT NULL DEFAULT 'ACTIVE',
  "modification_reason" varchar(500),
  "created_by" varchar(150) NOT NULL,
  "effective_from" timestamp NOT NULL,
  "effective_to" timestamp,
  "retention_years" int NOT NULL DEFAULT 7,
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "notification" (
  "notification_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36) NOT NULL,
  "individual_id" varchar(36),
  "consent_id" varchar(36),
  "event_type" notification_event_type_enum NOT NULL,
  "channel" notification_channel_enum NOT NULL,
  "recipient" varchar(254) NOT NULL,
  "subject" varchar(255),
  "body" text NOT NULL,
  "status" notification_status_enum NOT NULL DEFAULT 'PENDING',
  "retry_count" int NOT NULL DEFAULT 0,
  "sent_at" timestamp,
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "api_log" (
  "request_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36),
  "application_id" varchar(36),
  "endpoint" varchar(255) NOT NULL,
  "http_method" api_log_http_method_enum NOT NULL,
  "status_code" int NOT NULL,
  "ip_address" varchar(45),
  "response_time_ms" int,
  "created_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "event_log" (
  "event_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36) NOT NULL,
  "individual_id" varchar(36),
  "consent_id" varchar(36),
  "event_type" event_log_event_type_enum NOT NULL,
  "entity_type" varchar(100) NOT NULL,
  "affected_record_id" varchar(36) NOT NULL,
  "payload" text,
  "created_by" varchar(150) NOT NULL,
  "created_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "user_account" (
  "user_id" varchar(36) PRIMARY KEY,
  "org_id" varchar(36),
  "username" varchar(150) NOT NULL,
  "email" varchar(254) NOT NULL,
  "password_hash" varchar(255) NOT NULL,
  "first_name" varchar(50),
  "last_name" varchar(50),
  "is_active" boolean NOT NULL DEFAULT true,
  "last_login_at" timestamp,
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "updated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "role" (
  "role_id" varchar(36) PRIMARY KEY,
  "name" varchar(100) UNIQUE NOT NULL,
  "description" varchar(500),
  "is_system_role" boolean NOT NULL DEFAULT false,
  "created_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "user_role" (
  "user_role_id" varchar(36) PRIMARY KEY,
  "user_id" varchar(36) NOT NULL,
  "role_id" varchar(36) NOT NULL,
  "org_id" varchar(36),
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "upadated_at" timestamp NOT NULL DEFAULT (now())
);

CREATE TABLE "refresh_token" (
  "refresh_token_id" varchar(36) PRIMARY KEY,
  "token_id" varchar(36) UNIQUE NOT NULL,
  "user_id" varchar(36) NOT NULL,
  "token_hash" varchar(255) UNIQUE NOT NULL,
  "is_revoked" boolean NOT NULL DEFAULT false,
  "issued_at" timestamp NOT NULL DEFAULT (now()),
  "expires_at" timestamp NOT NULL,
  "revoked_at" timestamp
);

CREATE TABLE "password_reset_token" (
  "password_reset_token_id" varchar(36) PRIMARY KEY,
  "user_id" varchar(36) NOT NULL,
  "token_hash" varchar(255) UNIQUE NOT NULL,
  "is_used" boolean NOT NULL DEFAULT false,
  "requested_ip" varchar(45),
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "expires_at" timestamp NOT NULL,
  "used_at" timestamp
);

CREATE TABLE "individual_refresh_token" (
  "individual_refresh_token_id" varchar(36) PRIMARY KEY,
  "individual_id" varchar(36) NOT NULL,
  "token_hash" varchar(255) UNIQUE NOT NULL,
  "is_revoked" boolean NOT NULL DEFAULT false,
  "issued_at" timestamp NOT NULL DEFAULT (now()),
  "expires_at" timestamp NOT NULL,
  "revoked_at" timestamp
);

CREATE TABLE "individual_password_reset_token" (
  "individual_password_reset_token_token_id" varchar(36) PRIMARY KEY,
  "individual_id" varchar(36) NOT NULL,
  "token_hash" varchar(255) UNIQUE NOT NULL,
  "is_used" boolean NOT NULL DEFAULT false,
  "requested_ip" varchar(45),
  "created_at" timestamp NOT NULL DEFAULT (now()),
  "expires_at" timestamp NOT NULL,
  "used_at" timestamp
);

CREATE TABLE "api_key_validation_log" (
  "validation_id" varchar(36) PRIMARY KEY,
  "request_id" varchar(36) NOT NULL,
  "org_id" varchar(36),
  "key_type" api_key_validation_log_key_type_enum NOT NULL,
  "validation_order" tinyint NOT NULL,
  "is_valid" boolean NOT NULL,
  "failure_reason" varchar(255),
  "created_at" timestamp NOT NULL DEFAULT (now())
);

CREATE INDEX "org_index_0" ON "organization" ("status");

CREATE UNIQUE INDEX "org_index_1" ON "organization" ("organization_key");

CREATE INDEX "license_index_2" ON "license" ("org_id");

CREATE INDEX "license_index_3" ON "license" ("org_id", "status");

CREATE UNIQUE INDEX "license_index_4" ON "license" ("license_key");

CREATE INDEX "application_index_5" ON "application" ("org_id");

CREATE INDEX "individual_index_21" ON "individual" ("org_id");

CREATE INDEX "individual_index_23" ON "individual" ("email");

COMMENT ON COLUMN "organization"."organization_key" IS 'Hashed-Org-Key value; validated first in the key chain';

COMMENT ON COLUMN "license"."license_key" IS 'Hashed X-License-Key value; validated second in the key chain';

COMMENT ON COLUMN "application"."app_key" IS 'Hashed X-App-Key value; validated third in the key chain';

COMMENT ON COLUMN "application"."application_url" IS 'Application URL for verification if the requrest is comming from that app or not.';

COMMENT ON COLUMN "individual"."password_hash" IS 'Salted hash, set only once the individual self-registers/sets a password for the self-service portal; null for auto-created individuals who have never logged in';

COMMENT ON COLUMN "individual"."failed_login_attempts" IS 'Reset to 0 on successful login; used to trigger lockout';

COMMENT ON COLUMN "individual"."locked_until" IS 'Set after repeated failed logins; login is blocked until this time passes';

COMMENT ON COLUMN "consent"."consent_hash" IS 'Hex-encoded one-way hash of the consent content; raw content is never stored';

COMMENT ON COLUMN "consent"."modification_reason" IS 'Mandatory (enforced at application layer) whenever version > 1 or status = REVOKED';

COMMENT ON COLUMN "consent"."created_by" IS 'Actor (user_account.username, external system, or SYSTEM) that created this version';

COMMENT ON COLUMN "notification"."recipient" IS 'Email address, phone number, or device token depending on channel';

COMMENT ON COLUMN "event_log"."entity_type" IS 'e.g. CONSENT, INDIVIDUAL, USER_ACCOUNT';

COMMENT ON COLUMN "event_log"."affected_record_id" IS 'id of the affected entity';

COMMENT ON COLUMN "event_log"."payload" IS 'JSON snapshot/diff of the business event for tamper-evident audit';

COMMENT ON COLUMN "user_account"."org_id" IS 'Null for platform-level operators; set for tenant-scoped users';

COMMENT ON COLUMN "user_account"."password_hash" IS 'Salted password hash; raw password never stored';

COMMENT ON COLUMN "user_role"."org_id" IS 'Scopes the role grant; matches user_account.tenant_id in Release 1';

COMMENT ON COLUMN "refresh_token"."token_hash" IS 'Hash of the opaque refresh token; raw token never stored';

COMMENT ON COLUMN "password_reset_token"."token_hash" IS 'Hash of the single-use reset token emailed to the user';

COMMENT ON COLUMN "password_reset_token"."expires_at" IS 'Default 15 minutes after creation';

COMMENT ON COLUMN "individual_refresh_token"."token_hash" IS 'Hash of the opaque refresh token; raw token never stored';

COMMENT ON COLUMN "individual_password_reset_token"."token_hash" IS 'Hash of the single-use reset token emailed/texted to the individual';

COMMENT ON COLUMN "individual_password_reset_token"."expires_at" IS 'Default 15 minutes after creation';

COMMENT ON COLUMN "api_key_validation_log"."request_id" IS 'Correlates to api_log.request_id for the same inbound call';

COMMENT ON COLUMN "api_key_validation_log"."validation_order" IS '1=ORG, 2=LICENSE, 3=APP, 4=SUBSCRIPTION — enforced strictly in this order';

ALTER TABLE "consent" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE RESTRICT DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "consent" ADD FOREIGN KEY ("application_id") REFERENCES "application" ("app_id") ON DELETE RESTRICT DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "consent" ADD FOREIGN KEY ("individual_id") REFERENCES "individual" ("individual_id") ON DELETE RESTRICT DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "notification" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE RESTRICT DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "notification" ADD FOREIGN KEY ("individual_id") REFERENCES "individual" ("individual_id") ON DELETE SET NULL DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "api_log" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE SET NULL DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "api_log" ADD FOREIGN KEY ("application_id") REFERENCES "application" ("app_id") ON DELETE SET NULL DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "event_log" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE RESTRICT DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "event_log" ADD FOREIGN KEY ("individual_id") REFERENCES "individual" ("individual_id") ON DELETE SET NULL DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "user_account" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "user_role" ADD FOREIGN KEY ("user_id") REFERENCES "user_account" ("user_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "user_role" ADD FOREIGN KEY ("role_id") REFERENCES "role" ("role_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "user_role" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "refresh_token" ADD FOREIGN KEY ("user_id") REFERENCES "user_account" ("user_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "password_reset_token" ADD FOREIGN KEY ("user_id") REFERENCES "user_account" ("user_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "individual_refresh_token" ADD FOREIGN KEY ("individual_id") REFERENCES "individual" ("individual_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "individual_password_reset_token" ADD FOREIGN KEY ("individual_id") REFERENCES "individual" ("individual_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "api_key_validation_log" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE SET NULL DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "license" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "application" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "individual" ADD FOREIGN KEY ("org_id") REFERENCES "organization" ("org_id") ON DELETE CASCADE DEFERRABLE INITIALLY IMMEDIATE;
