import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.dynamicframe import DynamicFrame
from pyspark.sql.functions import col
from pyspark.sql.types import IntegerType

args = getResolvedOptions(sys.argv, ['JOB_NAME', 'input_path', 'output_path'])

sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

print(f"Reading from: {args['input_path']}")

datasource = glueContext.create_dynamic_frame.from_options(
    connection_type='s3',
    connection_options={'paths': [args['input_path']]},
    format='csv',
    format_options={'withHeader': True, 'separator': ','}
)

print(f'Row count: {datasource.count()}')

# Convert to Spark DataFrame
df = datasource.toDF()

# Drop nulls
df = df.dropna()

# Explicitly cast age and salary to INTEGER
df = df.withColumn("age", col("age").cast(IntegerType())) \
       .withColumn("salary", col("salary").cast(IntegerType()))

print("Schema after casting:")
df.printSchema()

# Convert back to DynamicFrame
cleaned = DynamicFrame.fromDF(df, glueContext, "cleaned")

print(f"Writing to: {args['output_path']}")

glueContext.write_dynamic_frame.from_options(
    frame=cleaned,
    connection_type='s3',
    connection_options={'path': args['output_path']},
    format='parquet'
)

job.commit()
print('Glue job completed successfully')