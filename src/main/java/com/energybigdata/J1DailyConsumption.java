package com.energybigdata;

import java.io.IOException;
import java.util.Locale;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.DoubleWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class J1DailyConsumption {

    private static final String[] CLIENTS = {
        "MT_366", "MT_150", "MT_020", "MT_010", "MT_083",
        "MT_270", "MT_306", "MT_291", "MT_230", "MT_068",
        "MT_300", "MT_303", "MT_265", "MT_346", "MT_295",
        "MT_240", "MT_299", "MT_102", "MT_314", "MT_241"
    };

    public static class DailyMapper
            extends Mapper<LongWritable, Text, Text, DoubleWritable> {

        private final Text outputKey = new Text();
        private final DoubleWritable outputValue = new DoubleWritable();

        public enum DataCounters {
            HEADER_ROWS,
            MALFORMED_ROWS,
            INVALID_MEASUREMENTS
        }

        @Override
        protected void map(
                LongWritable key,
                Text value,
                Context context
        ) throws IOException, InterruptedException {

            String line = value.toString().trim();

            if (line.isEmpty()) {
                return;
            }

            // Skip the CSV header.
            if (line.startsWith("timestamp,")) {
                context.getCounter(DataCounters.HEADER_ROWS).increment(1);
                return;
            }

            String[] fields = line.split(",", -1);

            // Expected: timestamp + 20 client measurements.
            if (fields.length != CLIENTS.length + 1) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            String timestamp = fields[0].trim();

            if (timestamp.length() < 10) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            String date = timestamp.substring(0, 10);

            for (int i = 0; i < CLIENTS.length; i++) {
                try {
                    double power = Double.parseDouble(fields[i + 1].trim());

                    if (!Double.isFinite(power) || power < 0) {
                        context.getCounter(
                            DataCounters.INVALID_MEASUREMENTS
                        ).increment(1);
                        continue;
                    }

                    outputKey.set(CLIENTS[i] + "," + date);
                    outputValue.set(power);

                    context.write(outputKey, outputValue);

                } catch (NumberFormatException e) {
                    context.getCounter(
                        DataCounters.INVALID_MEASUREMENTS
                    ).increment(1);
                }
            }
        }
    }

    public static class DailyReducer
            extends Reducer<Text, DoubleWritable, Text, Text> {

        private final Text outputValue = new Text();

        @Override
        protected void reduce(
                Text key,
                Iterable<DoubleWritable> values,
                Context context
        ) throws IOException, InterruptedException {

            double sumPower = 0.0;
            long count = 0;

            for (DoubleWritable value : values) {
                sumPower += value.get();
                count++;
            }

            if (count == 0) {
                return;
            }

            // Each measurement represents a 15-minute interval.
            double totalEnergyKWh = sumPower * 0.25;
            double averagePowerKW = sumPower / count;

            String result = String.format(
                Locale.ROOT,
                "%.6f,%.6f,%d",
                totalEnergyKWh,
                averagePowerKW,
                count
            );

            outputValue.set(result);
            context.write(key, outputValue);
        }
    }

    public static void main(String[] args) throws Exception {

        if (args.length != 2) {
            System.err.println(
                "Usage: J1DailyConsumption <input_path> <output_path>"
            );
            System.exit(2);
        }

        Configuration configuration = new Configuration();

        Job job = Job.getInstance(
            configuration,
            "J1 - Daily Consumption per Client"
        );

        job.setJarByClass(J1DailyConsumption.class);

        job.setMapperClass(DailyMapper.class);
        job.setReducerClass(DailyReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(DoubleWritable.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
