package com.energybigdata;

import java.io.IOException;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class J5MaxPeak {

    public enum DataCounters {
        INVALID_LINES
    }

    // Mapper : input = "timestamp,site,consumption_kwh"
    // Output key = site, value = "consumption_kwh,timestamp"
    public static class PeakMapper extends Mapper<LongWritable, Text, Text, Text> {
        private Text outKey = new Text();
        private Text outVal = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString().trim();
            if (line.isEmpty() || line.startsWith("timestamp")) {
                return; // skip empty lines & header
            }

            String[] parts = line.split(",");
            if (parts.length < 3) {
                context.getCounter(DataCounters.INVALID_LINES).increment(1);
                return;
            }

            String timestamp = parts[0].trim();
            String site = parts[1].trim();
            String kwhStr = parts[2].trim();

            if (timestamp.isEmpty() || site.isEmpty() || kwhStr.isEmpty()) {
                context.getCounter(DataCounters.INVALID_LINES).increment(1);
                return;
            }

            try {
                double kwh = Double.parseDouble(kwhStr);
                outKey.set(site);
                outVal.set(kwh + "," + timestamp);
                context.write(outKey, outVal);
            } catch (NumberFormatException e) {
                context.getCounter(DataCounters.INVALID_LINES).increment(1);
            }
        }
    }

    // Reducer : kay-lqa l-max consumption_kwh l-kol site o kay-7afed 3la timestamp
    public static class PeakReducer extends Reducer<Text, Text, Text, Text> {
        private Text result = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values, Context context)
                throws IOException, InterruptedException {
            double maxKwh = Double.NEGATIVE_INFINITY;
            String maxTimestamp = "";

            for (Text val : values) {
                String[] parts = val.toString().split(",", 2);
                if (parts.length < 2) continue;

                try {
                    double kwh = Double.parseDouble(parts[0]);
                    String ts = parts[1];
                    if (kwh > maxKwh) {
                        maxKwh = kwh;
                        maxTimestamp = ts;
                    }
                } catch (NumberFormatException ignored) {
                }
            }

            if (!maxTimestamp.isEmpty()) {
                // Output format: site \t max_kwh,timestamp
                result.set(maxKwh + "," + maxTimestamp);
                context.write(key, result);
            }
        }
    }

    // Driver
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: J5MaxPeak <input path> <output path>");
            System.exit(-1);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "J5 Max Peak Per Site");
        job.setJarByClass(J5MaxPeak.class);

        job.setMapperClass(PeakMapper.class);
        job.setReducerClass(PeakReducer.class);

        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
