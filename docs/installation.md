Hadoop Environment Installation and Configuration

1. Development Environment

Component

Version / Configuration

Operating System

Ubuntu 22.04.5 LTS

Environment

WSL2

Java

OpenJDK 11.0.33.1

Hadoop

3.4.3

Hadoop installation

/usr/local/hadoop

HDFS mode

Pseudo-distributed

SSH

Passwordless localhost authentication

2. Java Installation

Java JDK 11 was installed and configured.

java -version
javac -version
echo $JAVA_HOME

3. Hadoop Installation

Apache Hadoop 3.4.3 was installed in:

/usr/local/hadoop

Verification:

hadoop version

4. Hadoop Configuration

The following configuration files were modified:

core-site.xml: HDFS default filesystem.

hdfs-site.xml: replication factor and storage directories.

mapred-site.xml: MapReduce execution framework.

yarn-site.xml: NodeManager shuffle service.

5. SSH Configuration

Passwordless SSH authentication was configured.

Verification:

ssh localhost

Result: Successful localhost login without password.

6. HDFS Initialization

The NameNode was formatted successfully.

Storage directories:

/home/youssef/hadoopdata/namenode
/home/youssef/hadoopdata/datanode

7. HDFS Services

HDFS was started using:

start-dfs.sh

Verified processes:

NameNode

DataNode

SecondaryNameNode

8. Evidence

Screenshots and terminal outputs should be stored in:

docs/evidence/

Evidence to include:

Java version

Hadoop version

SSH localhost authentication

Hadoop XML configuration

Successful NameNode formatting

HDFS daemon processes

HDFS Web UI

YARN daemon processes and Web UI

Successful MapReduce execution

9. Hadoop Environment Variables

The following environment variables were configured in ~/.bashrc:

export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/usr/local/hadoop
export HADOOP_INSTALL=$HADOOP_HOME
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_HDFS_HOME=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_YARN_HOME=$HADOOP_HOME
export HADOOP_COMMON_LIB_NATIVE_DIR=$HADOOP_HOME/lib/native
export HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop

Hadoop binary directories were added to PATH.

Configuration was applied using:

source ~/.bashrc

10. Hadoop XML Configuration

Hadoop configuration files are located in:

/usr/local/hadoop/etc/hadoop/

10.1 core-site.xml

Default filesystem:

hdfs://localhost:9000

Property:

fs.defaultFS = hdfs://localhost:9000

10.2 hdfs-site.xml

HDFS replication factor:

dfs.replication = 1

NameNode storage directory:

file:///home/youssef/hadoopdata/namenode

DataNode storage directory:

file:///home/youssef/hadoopdata/datanode

10.3 mapred-site.xml

MapReduce execution framework:

mapreduce.framework.name = yarn

The Hadoop MapReduce application classpath was configured.

10.4 yarn-site.xml

The MapReduce shuffle service was configured:

yarn.nodemanager.aux-services = mapreduce_shuffle

The NodeManager environment variable whitelist was also configured.

11. YARN Configuration and Startup

YARN was configured to execute MapReduce applications.

YARN services were started using:

start-yarn.sh

The following processes were verified using:

jps

Expected processes:

ResourceManager
NodeManager

Together with the HDFS processes, the following five Hadoop services
were verified:

- NameNode
- DataNode
- SecondaryNameNode
- ResourceManager
- NodeManager

12. HDFS Project Directories

The following project directories were created in HDFS:

/projects/energy/raw
/projects/energy/clean
/projects/energy/output

Commands:

hdfs dfs -mkdir -p /projects/energy/raw
hdfs dfs -mkdir -p /projects/energy/clean
hdfs dfs -mkdir -p /projects/energy/output

Directory verification:

hdfs dfs -ls -R /projects/energy

13. Maven Installation

Apache Maven was installed using Ubuntu package management:

sudo apt update
sudo apt install maven -y

Maven version verification:

mvn -version

Verified version:

Apache Maven 3.6.3

Maven uses OpenJDK 11.0.33.1.

14. Maven Project Initialization

The Java project follows the standard Maven directory structure.

Directories:

src/main/java/com/energybigdata
src/test/java/com/energybigdata
target

The project configuration is defined in pom.xml.

Project information:

Group ID: com.energybigdata
Artifact ID: energy-consumption-analysis
Version: 1.0-SNAPSHOT
Packaging: jar

15. Hadoop Maven Dependencies

The following Hadoop dependencies were added to pom.xml:

- hadoop-common
- hadoop-mapreduce-client-core
- hadoop-mapreduce-client-jobclient

Dependency version:

3.4.3

Java compiler source and target:

11

The Maven configuration was validated successfully using:

mvn validate

Result:

BUILD SUCCESS

16. Installation Verification Summary

| Component | Verified version or configuration |
| Java | OpenJDK 11.0.33.1 |
| Hadoop | 3.4.3 |
| Maven | 3.6.3 |
| HDFS | hdfs://localhost:9000 |
| MapReduce framework | YARN |
| HDFS replication | 1 |
| SSH | Passwordless localhost authentication |
| Hadoop services | Five daemons verified |

17. Important Operational Notes

The NameNode was formatted during the initial Hadoop setup.

Do not execute:

hdfs namenode -format

again on an initialized cluster, because formatting can destroy
existing HDFS metadata and make stored data inaccessible.

Start HDFS using:

start-dfs.sh

Start YARN using:

start-yarn.sh

Check Hadoop processes using:

jps

Check HDFS directories using:

hdfs dfs -ls -R /projects/energy


18. Maven Build and Packaging

The Maven project was packaged using:

mvn clean package -DskipTests

The build generated the following JAR:

target/energy-consumption-analysis-1.0-SNAPSHOT.jar

The target directory contains:

- Compiled Java classes.
- Generated Maven build files.
- Packaged project JAR.

The JAR generation was verified successfully.

Note: The initial packaging was performed before the J1 Java
implementation. A subsequent build is required to package J1.
