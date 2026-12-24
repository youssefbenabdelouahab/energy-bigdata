
package com.energybigdata;

import java.io.IOException;
import java.time.YearMonth;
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
import org.apache.hadoop.util.GenericOptionsParser;

public class J4MonthlyConsumption {

    // MAPPER
    public static class MonthlyMapper extends
            Mapper<LongWritable, Text, Text, DoubleWritable> {

        private final Text outputKey = new Text();

        private final DoubleWritable outputValue =
            new DoubleWritable();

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

            // Extract the month in YYYY-MM format.
            String month =
                YearMonth.from(record.timestamp).toString();

            // Composite key: site,month
            outputKey.set(record.site + "," + month);

            // Energy already expressed in kWh.
            outputValue.set(record.energyKwh);

            context.write(outputKey, outputValue);
        }
    }

    // REDUCER
    public static class MonthlyReducer extends
            Reducer<Text, DoubleWritable, Text, Text> {

        private final Text outputValue = new Text();

        @Override
        protected void reduce(
                Text key,
                Iterable<DoubleWritable> values,
                Context context)
                throws IOException, InterruptedException {

            double totalEnergy = 0.0;

            // Sum all measurements for the site and month.
            for (DoubleWritable value : values) {
                totalEnergy += value.get();
            }

            String result = String.format(
                Locale.ROOT,
                "%.6f",
                totalEnergy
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
                "Usage: J4MonthlyConsumption "
                + "<input_path> <output_path>"
            );

            System.exit(2);
        }

        // CSV output separator.
        conf.set(
            "mapreduce.output.textoutputformat.separator",
            ","
        );

        Job job = Job.getInstance(
            conf,
            "J4 - Monthly Energy Consumption per Site"
        );

        job.setJarByClass(J4MonthlyConsumption.class);

        job.setMapperClass(MonthlyMapper.class);
        job.setReducerClass(MonthlyReducer.class);

        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(DoubleWritable.class);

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
