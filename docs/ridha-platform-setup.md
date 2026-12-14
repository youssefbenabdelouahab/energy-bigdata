# Sprint 0 — Platform and YARN Verification

**Contributor:** Ridha Abataoui

## 1. Development environment

| Component | Version / Configuration |
|---|---|
| Operating system | Ubuntu 22.04.5 LTS |
| Virtualization | VirtualBox |
| Java | OpenJDK 11.0.33.1 |
| Maven | 3.6.3 |
| Python | 3.10.12 |
| Hadoop | 3.4.2 |
| Deployment mode | Pseudo-distributed |
| HDFS endpoint | hdfs://localhost:9000 |
| Replication factor | 1 |
| Processing framework | YARN |

## 2. Platform configuration

JAVA_HOME: `/usr/lib/jvm/java-11-openjdk-amd64`

HADOOP_HOME: `/usr/local/hadoop/hadoop-3.4.2`

Java 11 was configured in `.bashrc` and `hadoop-env.sh` to align with the Maven project requirements.

## 3. Cluster startup

- `start-dfs.sh`
- `start-yarn.sh`
- `mapred --daemon start historyserver`
- `jps`

All six Hadoop services were verified: NameNode, DataNode, SecondaryNameNode, ResourceManager, NodeManager and JobHistoryServer.

## 4. Maven build verification

Command: `mvn clean package -DskipTests`

Result: BUILD SUCCESS

Generated artifact: `target/energy-consumption-analysis-1.0-SNAPSHOT.jar`

## 5. MapReduce WordCount validation

The Hadoop WordCount example was executed using YARN.

Input: `/projects/energy/platform-test/input`

Output: `/projects/energy/platform-test/output`

| Word | Expected | Actual |
|---|---:|---:|
| energy | 2 | 2 |
| hadoop | 2 | 2 |
| yarn | 1 | 1 |

All word counts matched the expected results.

## 6. Troubleshooting

An HDFS write failure occurred because the virtual disk reached 97% utilization. DataNode logs confirmed a DiskOutOfSpaceException.

Unused installation archives were removed, increasing available storage from approximately 744 MB to 3.1 GB.

The HDFS upload and WordCount execution subsequently succeeded without formatting or reinstalling Hadoop.

## 7. Evidence

Evidence is stored in `docs/evidence/rida/sprint0/`.

## 8. Compatibility note

The local Hadoop installation uses version 3.4.2, while the Maven project declares Hadoop 3.4.3 dependencies. Compilation succeeded. Runtime compatibility with the project's custom MapReduce jobs remains to be verified.
