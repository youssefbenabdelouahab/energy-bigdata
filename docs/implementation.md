# Energy Big Data - Java MapReduce Implementation

## 1. Introduction

This document describes the implementation of the Energy Big Data
project using Apache Hadoop MapReduce and Java.

The objective is to analyze electricity consumption patterns
across selected clients and time periods.

Five MapReduce jobs are planned:

- J1: Daily consumption per client.
- J2: Monthly consumption per client.
- J3: Top 10 clients by annual consumption.
- J4: Peak consumption periods.
- J5: LOW, MEDIUM and HIGH group comparison.

## 2. Development Environment

The project is developed using the following environment:

- Operating system: Ubuntu 22.04.5 LTS.
- Virtual environment: WSL2.
- Java: OpenJDK 11.0.33.1.
- Apache Hadoop: 3.4.3.
- Apache Maven: 3.6.3.
- Storage: Hadoop Distributed File System (HDFS).
- Execution framework: YARN.
- Programming language: Java.

## 3. Maven Project Configuration

The project uses Apache Maven to manage dependencies,
compile Java source files and package the application.

Project coordinates:

- Group ID: com.energybigdata
- Artifact ID: energy-consumption-analysis
- Version: 1.0-SNAPSHOT
- Packaging: JAR
- Java source and target: 11
- Hadoop version: 3.4.3

The Hadoop dependencies configured in pom.xml are:

- hadoop-common
- hadoop-mapreduce-client-core
- hadoop-mapreduce-client-jobclient

## 4. Java Project Structure

The project follows the standard Maven directory structure.

Main source directory:
src/main/java/com/energybigdata/

Test source directory:
src/test/java/com/energybigdata/

Main implementation class:
J1DailyConsumption.java

The J1DailyConsumption class contains:

- DailyMapper: processes input records.
- DailyReducer: calculates daily consumption statistics.
- Main method: configures and launches the Hadoop job.

## 5. MapReduce Implementation Strategy

The application uses Hadoop's native Java MapReduce API.

Each MapReduce job follows three main stages:

1. Mapper: reads input records and generates intermediate key-value pairs.
2. Shuffle and Sort: groups intermediate values by key.
3. Reducer: aggregates values and produces the final results.

The Mapper and Reducer classes are implemented in Java.

Hadoop YARN manages job execution and cluster resources.

## 6. J1 - Daily Consumption per Client

### 6.1 Objective

J1 calculates daily electricity consumption statistics
for each of the 20 selected clients.

The input is the processed CSV file containing:

- One timestamp column.
- Twenty client measurement columns.
- Power measurements expressed in kW.

### 6.2 Mapper Processing

The DailyMapper performs the following operations:

1. Reads one CSV record.
2. Skips the header.
3. Extracts the date from the timestamp.
4. Reads each client's power measurement.
5. Generates an intermediate key-value pair.

The intermediate key is composed of:

client_id,date

The intermediate value is the measured power in kW.

### 6.3 Reducer Processing

The DailyReducer receives all measurements associated
with the same client and date.

It calculates:

- Sum of power measurements.
- Number of valid measurements.
- Total daily energy in kWh.
- Average power in kW.

### 6.4 Calculation Formulas

Each measurement represents a 15-minute interval.

Interval duration = 15 / 60 = 0.25 hours

Daily energy:

E_daily = Sum(P_i) * 0.25

Average power:

P_average = Sum(P_i) / N

Where:

- P_i is a power measurement in kW.
- N is the number of valid measurements.
- E_daily is the daily energy in kWh.
- P_average is the average power in kW.

The actual measurement count is used because daylight
saving time can produce days with different interval counts.

### 6.5 HDFS Input and Output

J1 reads the processed consumption dataset from HDFS.

Input path:

/projects/energy/clean/selected_consumption.csv

Output path:

/projects/energy/output/j1_daily

The output directory is created automatically by Hadoop
when the MapReduce job executes successfully.

The output contains:

- Client identifier.
- Calendar date.
- Total daily energy in kWh.
- Average power in kW.
- Number of measurements.

### 6.6 Job Execution

The job is launched using the Hadoop command:

hadoop jar target/energy-consumption-analysis-1.0-SNAPSHOT.jar \
com.energybigdata.J1DailyConsumption \
/projects/energy/clean/selected_consumption.csv \
/projects/energy/output/j1_daily

## 7. Implementation Progress

### 7.1 Project Setup

- [x] Maven project initialized.
- [x] Hadoop dependencies configured.
- [x] Java source directory created.
- [x] Java package created.

### 7.2 MapReduce Jobs

- [x] J1 Java source code written.
- [ ] J1 compilation verified.
- [ ] J1 execution on YARN.
- [ ] J1 output validation.
- [ ] J2 implementation.
- [ ] J3 implementation.
- [ ] J4 implementation.
- [ ] J5 implementation.

### 7.3 Next Steps

The next development stage is to compile the J1 Java
implementation, resolve any compilation errors and
execute the job using Hadoop YARN.

Results will be validated before proceeding to J2.

## 8. J1 Compilation Verification

J1 was successfully compiled using Apache Maven.

Command:

mvn clean package -DskipTests

Compilation results:

- Maven build status: BUILD SUCCESS.
- Java source files compiled: 1.
- Compilation errors: 0.
- J1 Mapper class generated.
- J1 Reducer class generated.
- J1 main class generated.
- Executable JAR successfully packaged.

Generated artifact:

target/energy-consumption-analysis-1.0-SNAPSHOT.jar

The generated JAR was inspected using the jar command.
All expected J1 classes were found inside the archive.


## 9. J1 Execution and Validation

### 9.1 Execution Environment

J1 was executed successfully using Hadoop 3.4.3,
YARN, and the native Java MapReduce API.

### 9.2 Runtime Configuration Fix

The initial execution failed because the YARN ApplicationMaster
could not load required Hadoop classes.

The problem was resolved by:
- Defining HADOOP_MAPRED_HOME for the ApplicationMaster,
  Mapper, and Reducer environments.
- Extending mapreduce.application.classpath to include
  Hadoop Common, HDFS, YARN, and MapReduce libraries.
- Restarting YARN to reload the configuration.

No changes to the dataset or J1 Java implementation were required.

### 9.3 Execution Results

The J1 job completed successfully.

| Metric | Result |
|---|---:|
| Map input records | 140257 |
| Map output records | 2805120 |
| Reduce input groups | 29240 |
| Reduce output records | 29240 |
| Map tasks | 1 |
| Reduce tasks | 1 |
| Failed shuffles | 0 |
| Output file size | 1266022 bytes |

The HEADER_ROWS counter reported one header row.

### 9.4 Output Validation

The output was verified in HDFS at:

/projects/energy/output/j1_daily

The directory contains:
- _SUCCESS
- part-r-00000

The output file contains exactly 29240 records,
matching the Reduce output records counter.

Sample records were inspected to verify the output structure:
client, date, total energy, average power, and measurement count.

### 9.5 J1 Status

J1 Daily Consumption is implemented, compiled,
executed successfully, and its output record count
and sample structure have been verified.
