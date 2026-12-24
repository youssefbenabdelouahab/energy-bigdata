
package com.energybigdata;

import java.io.IOException;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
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
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {

            String line = value.toString().trim();

            if (line.isEmpty()) {
                return;
            }

            if (line.equals("timestamp,client,energy_kwh")) {
                context.getCounter(DataCounters.HEADER_ROWS).increment(1);
                return;
            }

            String[] fields = line.split(",", -1);

            if (fields.length != 3) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            String timestamp = fields[0].trim();
            String client = fields[1].trim();

            try {
                LocalDate date = LocalDate.parse(
                    timestamp.substring(0, 10),
                    DateTimeFormatter.ISO_LOCAL_DATE
                );

                if (client.isEmpty()) {
                    context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                    return;
                }

                double energy = Double.parseDouble(fields[2].trim());

                if (!Double.isFinite(energy) || energy < 0) {
                    context.getCounter(DataCounters.INVALID_MEASUREMENTS).increment(1);
                    return;
                }

                outputKey.set(client + "," + date);
                outputValue.set(energy);

                context.write(outputKey, outputValue);

            } catch (Exception e) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
            }
        }
    }

    public static class DailyReducer
            extends Reducer<Text, DoubleWritable, Text, Text> {

        private final Text outputValue = new Text();

        @Override
        protected void reduce(Text key, Iterable<DoubleWritable> values,
                Context context) throws IOException, InterruptedException {

            double totalEnergy = 0.0;
            long count = 0;

            for (DoubleWritable value : values) {
                totalEnergy += value.get();
                count++;
            }

            if (count == 0) {
                return;
            }

            double averageEnergy = totalEnergy / count;

            String result = String.format(
                Locale.ROOT,
                "%.6f,%.6f,%d",
                totalEnergy,
                averageEnergy,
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
