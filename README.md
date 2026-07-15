**Serverless Data Pipeline on AWS**
A data pipeline I built to learn how cloud-based ETL works in practice. The idea is simple — you send a CSV file to an API endpoint, and the system automatically validates it, stores it, transforms it into a better format, and emails you when it's done. Everything runs serverless, meaning no EC2 instances, no servers to manage, nothing to keep running when idle.
________________________________________

**Why I built this**
I wanted to understand how data actually moves through a cloud system end to end — not just individual services in isolation, but how they talk to each other. Step Functions was the part that surprised me the most. Before this project I would have just chained Lambda functions together. Using a state machine made the error handling and branching so much cleaner.

________________________________________

**What it does**
You POST a base64-encoded CSV to the API Gateway endpoint. From there:
1.	Lambda (ingest) decodes the file, checks it has a valid header and at least one row, generates a job ID, and saves the raw CSV to S3
2.	Step Functions kicks off and orchestrates everything from here
3.	AWS Glue reads the raw CSV, drops null rows, casts columns to the right types, and writes the output as Parquet back to S3
4.	Depending on whether Glue succeeded or failed, Step Functions routes to the appropriate branch
5.	Lambda (notify) builds an HTML email and sends it via SES — green for success, red for failure
6.	SNS publishes an alert to the notification topic (I have my own email subscribed here separately from the user-facing SES email)
7.	CloudWatch is watching the whole thing — alarms on Lambda errors and Step Functions failures, all routed back to the same SNS topic
8.	
________________________________________
**Cloud data flow diagram**

<img width="1292" height="933" alt="image" src="https://github.com/user-attachments/assets/53f53b82-0cd2-4cf3-9917-2024b588bdfd" />


