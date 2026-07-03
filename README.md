# Cloud Instance State Tracker – Event-Driven AWS Architecture

## Overview

Modern cloud environments continuously create, terminate, stop, and restart services. In production, one of the biggest operational challenges is tracking **who changed a service, when the change occurred, and what the current state is**.

To simulate this real-world production problem, I built a **Cloud Instance State Tracker**, an event-driven architecture that monitors EC2 instance state changes, records complete state history, sends notifications, and generates analytics for operational visibility.

Although this project uses EC2 instances as the event source, the same architecture can easily be extended to monitor other AWS resources such as S3 buckets, RDS instances, ECS services, or even business events like order processing.

---

## Objectives

The solution was designed to:

* Track every EC2 instance state transition.
* Maintain a complete historical record of state changes.
* Notify administrators whenever important events occur.
* Store analytical data for reporting.
* Ensure reliable event delivery.
* Prevent duplicate event processing using idempotency.

---

## Technology Stack

### 1. EC2 Instance (Event Producer)

The EC2 instance acts as the event producer. Whenever its state changes (Running, Stopped, Terminated, Rebooted, etc.), AWS generates an event.

In real-world systems, the producer could also be an application, microservice, S3 bucket, ECS task, or any AWS resource capable of generating events.

---

### 2. EventBridge (Event Bus)

Amazon EventBridge captures the EC2 state change event and acts as the central event bus.

Using the fan-out architecture pattern, EventBridge distributes the same event to multiple consumers without requiring the producer to know who the consumers are.

This keeps the architecture loosely coupled and highly scalable.

---

### 3. Amazon SQS

Each consumer receives events through its own SQS queue.

SQS provides:

* Reliable message storage
* Retry capability
* Decoupling between services
* Independent processing speed

If a consumer is temporarily unavailable, SQS stores the event until it is successfully processed or until the configured message retention period expires.

---

### 4. Dead Letter Queue (DLQ)

Each SQS queue is configured with a Dead Letter Queue.

If a Lambda function fails to process a message after the configured retry attempts, the message is moved to the DLQ for investigation.

After fixing the issue, failed messages can be redriven back to the source queue for reprocessing.

---

### 5. AWS Lambda

Lambda functions consume messages from SQS and execute the business logic.

Each Lambda performs a specific responsibility such as:

* Processing instance state changes
* Storing historical records
* Updating analytics
* Publishing notifications

Using separate Lambda functions keeps the architecture modular and easier to maintain.

---

### 6. Amazon SNS

After processing an event, the notification Lambda publishes a message to an SNS topic.

SNS then delivers notifications through supported protocols such as:

* Email
* SMS
* HTTP endpoints

This enables administrators to receive real-time alerts whenever important instance state changes occur.

---

### 7. DynamoDB

DynamoDB is used for two primary purposes:

**History Table**

Stores every instance state transition, allowing complete auditing of lifecycle events.

**Analytics Table**

Stores aggregated information used for reporting and operational insights.

---

## Architecture Workflow

```
                     +-----------------------+
                     |     EventBridge       |
                     +-----------+-----------+
                                 |
          -------------------------------------------------
          |                     |                        |
          |                     |                        |
       SQS Queue             SQS Queue              SQS Queue
          |                     |                        |
       Lambda               Lambda                 Lambda
          |                     |                        |
      SNS Topic          History Table          Analytics Table
          |
       Email Alerts
```

---

## Idempotency

One of the most important production-grade features implemented in this project is **idempotency**.

In distributed systems, duplicate events may be delivered due to retries or network failures.

Without idempotency, processing the same event multiple times could:

* Send duplicate emails
* Insert duplicate records
* Generate incorrect analytics
* Increase operational costs

To prevent this, every incoming event contains a unique Event ID.

Before processing an event, the Lambda function checks a dedicated DynamoDB Idempotency table.

The workflow is:

1. Receive the event.
2. Read the Event ID.
3. Check whether the Event ID already exists.
4. If it exists, skip processing.
5. If it does not exist, process the event and store the Event ID.

This guarantees that each event is processed only once, even if AWS delivers duplicate messages.

---

## Key AWS Concepts Demonstrated

* Event-Driven Architecture
* Fan-Out Pattern
* Asynchronous Communication
* Loosely Coupled Services
* Serverless Computing
* Message Queuing
* Dead Letter Queues
* Retry Mechanism
* Idempotent Processing
* Event Routing
* Analytics Pipeline
* Notification System
* High Reliability
* Scalability
* Fault Tolerance

---

## Outcome

This project simulates a real production monitoring system capable of tracking every EC2 instance state transition, preserving historical records, generating analytics, and sending real-time notifications.

By combining EventBridge, SQS, Lambda, SNS, and DynamoDB, the solution provides a scalable, fault-tolerant, and production-ready event-driven architecture that can be extended to monitor virtually any AWS service.
