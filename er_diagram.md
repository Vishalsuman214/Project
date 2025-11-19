# Entity-Relationship Diagram for Alertify Reminder Application

## Overview
This document presents the complete Entity-Relationship (ER) diagram for the Alertify reminder application. The diagram shows all entities, their attributes, relationships, and constraints in the system.

## Entities and Attributes

### 1. User Entity
**Primary Key:** id (UUID)

**Attributes:**
- id: String (UUID) - Unique identifier
- email: String - User's email address (unique, required)
- password_hash: String - Hashed password for authentication (required)
- email_credentials: String - User's Gmail address for sending reminders
- app_password: String - Gmail app password for SMTP authentication
- is_email_confirmed: Boolean - Email verification status (default: true)
- verification_token: String - Token for email verification
- reset_token: String - Token for password reset
- reset_token_expiry: String - Expiry time for reset token
- profile_picture: String - Path to profile picture
- bio: String - User biography

### 2. Reminder Entity
**Primary Key:** id (UUID)

**Attributes:**
- id: String (UUID) - Unique identifier
- user_id: String (UUID) - Foreign key referencing User.id (required)
- title: String - Reminder title (required)
- description: String - Reminder description
- reminder_time: String - Scheduled reminder time (YYYY-MM-DD HH:MM:SS) (required)
- recipient_email: String - Email address to receive the reminder
- is_completed: Boolean - Completion status (default: false)
- is_deleted: Boolean - Soft delete flag (default: false)
- deleted_at: String - Timestamp when reminder was deleted
- created_at: String - Timestamp when reminder was created

## Relationships

### User → Reminder (One-to-Many)
- **Cardinality:** One user can have zero or more reminders
- **Participation:** Partial participation (user may exist without reminders)
- **Foreign Key:** Reminder.user_id references User.id
- **Referential Integrity:** CASCADE on delete (reminders are soft-deleted)

## Complete ER Diagram (Visual Representation)

```
┌─────────────────────────────────────────────────────────────┐
│                          USER                              │
├─────────────────────────────────────────────────────────────┤
│ ◄●► id (PK) : String (UUID)                              │
│                                                            │
│ ◄► email : String (Unique, Required)                      │
│ ◄► password_hash : String (Required)                      │
│ ◄► email_credentials : String                             │
│ ◄► app_password : String                                  │
│ ◄► is_email_confirmed : Boolean (Default: true)           │
│ ◄► verification_token : String                            │
│ ◄► reset_token : String                                   │
│ ◄► reset_token_expiry : String                            │
│ ◄► profile_picture : String                               │
│ ◄► bio : String                                           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ 1
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                        REMINDER                             │
├─────────────────────────────────────────────────────────────┤
│ ◄●► id (PK) : String (UUID)                              │
│                                                            │
│ ◄► user_id (FK) : String (UUID) → User.id                 │
│ ◄► title : String (Required)                              │
│ ◄► description : String                                   │
│ ◄► reminder_time : String (Required)                      │
│ ◄► recipient_email : String                               │
│ ◄► is_completed : Boolean (Default: false)                │
│ ◄► is_deleted : Boolean (Default: false)                  │
│ ◄► deleted_at : String                                    │
│ ◄► created_at : String                                    │
└─────────────────────────────────────────────────────────────┘

Legend:
● Primary Key
► Required Attribute
○ Optional Attribute
```

## Detailed Schema with Constraints

### User Collection (MongoDB Document Structure)
```json
{
  "_id": ObjectId("..."),
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": {
    "type": "string",
    "required": true,
    "unique": true,
    "format": "email"
  },
  "password_hash": {
    "type": "string",
    "required": true,
    "minLength": 8
  },
  "email_credentials": {
    "type": "string",
    "format": "email"
  },
  "app_password": {
    "type": "string",
    "encrypted": true
  },
  "is_email_confirmed": {
    "type": "boolean",
    "default": true
  },
  "verification_token": "string",
  "reset_token": "string",
  "reset_token_expiry": "ISO8601 datetime string",
  "profile_picture": "string (file path)",
  "bio": {
    "type": "string",
    "maxLength": 500
  }
}
```

### Reminder Collection (MongoDB Document Structure)
```json
{
  "_id": ObjectId("..."),
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "user_id": {
    "type": "string",
    "required": true,
    "references": "User.id"
  },
  "title": {
    "type": "string",
    "required": true,
    "maxLength": 200
  },
  "description": {
    "type": "string",
    "maxLength": 1000
  },
  "reminder_time": {
    "type": "string",
    "required": true,
    "format": "YYYY-MM-DD HH:MM:SS"
  },
  "recipient_email": {
    "type": "string",
    "format": "email"
  },
  "is_completed": {
    "type": "boolean",
    "default": false
  },
  "is_deleted": {
    "type": "boolean",
    "default": false
  },
  "deleted_at": "ISO8601 datetime string",
  "created_at": {
    "type": "string",
    "default": "current_timestamp"
  }
}
```

## Relationship Details

### Cardinality and Participation
```
User (1) ────────► Reminder (0..*)
```

- **One User** can have **zero or more Reminders**
- **Each Reminder** belongs to **exactly one User**
- **Participation**: Partial for both entities (users can exist without reminders, reminders must have users)

### Foreign Key Constraints
- `Reminder.user_id` → `User.id`
- **NOT NULL** constraint on `user_id`
- **Referential Integrity**: Must reference existing User
- **On Delete**: Soft delete reminders (set `is_deleted = true`)

## Database Indexes (Performance Optimization)

### User Collection Indexes:
1. **Primary Index**: `{ id: 1 }` (unique)
2. **Email Index**: `{ email: 1 }` (unique)
3. **Reset Token Index**: `{ reset_token: 1 }` (for password reset)
4. **Compound Index**: `{ email: 1, is_email_confirmed: 1 }`

### Reminder Collection Indexes:
1. **Primary Index**: `{ id: 1 }` (unique)
2. **User Index**: `{ user_id: 1 }` (for user's reminders)
3. **Scheduling Index**: `{ reminder_time: 1, is_completed: 1 }` (for due reminders)
4. **User-Time Index**: `{ user_id: 1, reminder_time: 1 }` (for user-specific scheduling)
5. **Status Index**: `{ is_deleted: 1, user_id: 1 }` (for recycle bin)

## Data Integrity Rules

### Business Rules:
1. **Email Uniqueness**: No two users can have the same email address
2. **Future Reminders**: `reminder_time` must be in the future during creation
3. **Email Validation**: All email fields must contain valid email addresses
4. **Soft Delete**: Deleted reminders are marked, not removed from database
5. **Authentication**: Users must have valid credentials for email sending

### Validation Rules:
- **User Email**: Required, unique, valid email format
- **Password**: Required, minimum 8 characters, properly hashed
- **Reminder Title**: Required, maximum 200 characters
- **Reminder Time**: Required, valid datetime format, future date
- **Recipient Email**: Optional, but must be valid email if provided

## System Data Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   User      │    │  Reminder   │    │   Email     │
│ Registration│───►│  Creation  │───►│  Service    │
└─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ User Table  │    │Reminder     │    │ SMTP Server │
│ (MongoDB)   │    │ Table       │    │ (Gmail)     │
└─────────────┘    └─────────────┘    └─────────────┘
```

## ER Diagram in Crow's Foot Notation

```
┌─────────────────┐             ┌─────────────────┐
│      USER       │1────────────│    REMINDER     │
├─────────────────┤             ├─────────────────┤
│ id (PK)         │             │ id (PK)         │
│ email           │             │ user_id (FK)    │
│ password_hash   │             │ title           │
│ email_credentials│            │ description     │
│ app_password    │             │ reminder_time   │
│ ...             │             │ recipient_email │
└─────────────────┘             │ is_completed    │
                                │ is_deleted      │
                                │ ...             │
                                └─────────────────┘
```

This complete ER diagram provides a comprehensive view of the Alertify application's data model, relationships, constraints, and business rules.
