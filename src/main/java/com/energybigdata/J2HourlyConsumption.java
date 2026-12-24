
package com.energybigdata;

import java.io.DataInput;
import java.io.DataOutput;
import java.io.IOException;
import java.util.Locale;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.io.Writable;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.util.GenericOptionsParser;

public class J2HourlyConsumption {

    // Intermediate value: energy sum and measurement count.
    public static class SumCountWritable implements Writable {

        private double sum;
        private long count;

        public SumCountWritable() {
        }

        public void set(double sum, long count) {
            this.sum = sum;
            this.count = count;
        }

        public double getSum() {
            return sum;
        }

        public long getCount() {
            return count;
        }

        @Override
        public void write(DataOutput out) throws IOException {
            out.writeDouble(sum);
            out.writeLong(count);
        }

        @Override
        public void readFields(DataInput in) throws IOException {
            sum = in.readDouble();
            count = in.readLong();
        }
    }

    // MAPPER
    public static class HourlyMapper extends
            Mapper<LongWritable, Text, Text, SumCountWritable> {

        private final Text outputKey = new Text();

        private final SumCountWritable outputValue =
            new SumCountWritable();

        @Override
        protected void map(
                LongWritable key,
                Text value,
                Context context)
                throws IOException, InterruptedException {

            EnergyRecord record =
                EnergyRecord.parse(value.toString(), context);

            if (record == null) {
                return;
            }

            String hour = String.format(
                Locale.ROOT,
                "%02d",
                record.timestamp.getHour()
            );

            outputKey.set(hour);
            outputValue.set(record.energyKwh, 1);

            context.write(outputKey, outputValue);
        }
    }

    // COMBINER
    public static class HourlyCombiner extends
            Reducer<Text, SumCountWritable,
                    Text, SumCountWritable> {

        private final SumCountWritable outputValue =
            new SumCountWritable();

        @Override
        protected void reduce(
                Text key,
                Iterable<SumCountWritable> values,
                Context context)
                throws IOException, InterruptedException {

            double total = 0.0;
            long count = 0;

            for (SumCountWritable value : values) {
                total += value.getSum();
                count += value.getCount();
            }

            outputValue.set(total, count);

            context.write(key, outputValue);
        }
    }

    // REDUCER
    public static class HourlyReducer extends
            Reducer<Text, SumCountWritable, Text, Text> {

        private final Text outputValue = new Text();

        @Override
        protected void reduce(
                Text key,
                Iterable<SumCountWritable> values,
                Context context)
                throws IOException, InterruptedException {

            double total = 0.0;
            long count = 0;

            for (SumCountWritable value : values) {
                total += value.getSum();
                count += value.getCount();
            }

            if (count == 0) {
                return;
            }

            double average = total / count;

            String result = String.format(
                Locale.ROOT,
                "%.6f,%.6f,%d",
                total,
                average,
                count
            );

            outputValue.set(result);

            context.write(key, outputValue);
        }
    }

    // JOB CONFIGURATION
    public static void main(String[] args) throws Exception {

        Configuration conf = new Configuration();

        String[] paths =
            new GenericOptionsParser(conf, args)
                .getRemainingArgs();

        if (paths.length != 2) {
            System.err.println(
                "Usage: J2HourlyConsumption "
                + "<input_path> <output_path>"
            );
            System.exit(2);
        }

        // Use CSV instead of Hadoop's default tab separator.
        conf.set(
            "mapreduce.output.textoutputformat.separator",
            ","
        );

        Job job = Job.getInstance(
            conf,
            "J2 - Hourly Energy Consumption"
        );

        job.setJarByClass(J2HourlyConsumption.class);

        job.setMapperClass(HourlyMapper.class);
        job.setCombinerClass(HourlyCombiner.class);
        job.setReducerClass(HourlyReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(SumCountWritable.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        job.setNumReduceTasks(1);

        FileInputFormat.addInputPath(
            job, new Path(paths[0])
        );

        FileOutputFormat.setOutputPath(
            job, new Path(paths[1])
        );

        System.exit(
            job.waitForCompletion(true) ? 0 : 1
        );
    }
}
