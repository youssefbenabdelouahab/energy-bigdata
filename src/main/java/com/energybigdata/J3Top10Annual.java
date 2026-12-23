
package com.energybigdata;

import java.io.IOException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

public class J3Top10Annual {

    public enum DataCounters {
        MALFORMED_ROWS,
        INVALID_MEASUREMENTS
    }

    // JOB 1 MAPPER:
    // Extract year and site from J1 output.
    public static class AnnualMapper
            extends Mapper<LongWritable, Text, Text, Text> {

        private final Text outputKey = new Text();
        private final Text outputValue = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {

            String line = value.toString().trim();

            if (line.isEmpty()) {
                return;
            }

            // J1 format:
            // site,date<TAB>total_kwh,avg_kwh,count

            String[] parts = line.split("\t", -1);

            if (parts.length != 2) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            String[] keyFields = parts[0].split(",", -1);
            String[] valueFields = parts[1].split(",", -1);

            if (keyFields.length != 2 || valueFields.length != 3) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            try {
                String site = keyFields[0].trim();
                LocalDate date = LocalDate.parse(keyFields[1].trim());

                double dailyTotal =
                        Double.parseDouble(valueFields[0].trim());

                if (site.isEmpty()) {
                    context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                    return;
                }

                if (!Double.isFinite(dailyTotal) || dailyTotal < 0) {
                    context.getCounter(DataCounters.INVALID_MEASUREMENTS).increment(1);
                    return;
                }

                String year = String.valueOf(date.getYear());

                outputKey.set(year + "," + site);
                outputValue.set(String.valueOf(dailyTotal));

                context.write(outputKey, outputValue);

            } catch (Exception e) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
            }
        }
    }

    // JOB 1 REDUCER:
    // Calculate annual consumption for each site.
    public static class AnnualReducer
            extends Reducer<Text, Text, Text, Text> {

        private final Text outputKey = new Text();
        private final Text outputValue = new Text();

        @Override
        protected void reduce(Text key, Iterable<Text> values,
                Context context) throws IOException, InterruptedException {

            double annualTotal = 0.0;

            for (Text value : values) {
                double dailyTotal = Double.parseDouble(value.toString());
                annualTotal += dailyTotal;
            }

            if (!Double.isFinite(annualTotal)) {
                context.getCounter(DataCounters.INVALID_MEASUREMENTS).increment(1);
                return;
            }

            outputKey.set(key);

            outputValue.set(
                    String.format(Locale.ROOT, "%.6f", annualTotal)
            );

            context.write(outputKey, outputValue);
        }
    }

    // JOB 2 MAPPER:
    // Read annual totals and prepare them for global ranking.
    public static class RankingMapper
            extends Mapper<LongWritable, Text, Text, Text> {

        private final Text outputKey = new Text();
        private final Text outputValue = new Text();

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {

            String line = value.toString().trim();

            if (line.isEmpty()) {
                return;
            }

            // Job 1 format:
            // year,site<TAB>annual_total

            String[] parts = line.split("\t", -1);

            if (parts.length != 2) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            String[] keyFields = parts[0].split(",", -1);

            if (keyFields.length != 2) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                return;
            }

            try {
                String year = keyFields[0].trim();
                String site = keyFields[1].trim();
                double annualTotal = Double.parseDouble(parts[1].trim());

                int selectedYear = context.getConfiguration()
                        .getInt("j3.selected.year", -1);

                if (!year.equals(String.valueOf(selectedYear))) {
                    return;
                }

                if (site.isEmpty()) {
                    context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                    return;
                }

                if (!Double.isFinite(annualTotal) || annualTotal < 0) {
                    context.getCounter(DataCounters.INVALID_MEASUREMENTS).increment(1);
                    return;
                }

                // All records use the same key so one reducer
                // can compare every site for the selected year.
                outputKey.set("TOP10");
                outputValue.set(site + "," + annualTotal);

                context.write(outputKey, outputValue);

            } catch (Exception e) {
                context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
            }
        }
    }

    // JOB 2 REDUCER:
    // Sort all sites and output the Top 10.
    public static class RankingReducer
            extends Reducer<Text, Text, Text, Text> {

        @Override
        protected void reduce(Text key, Iterable<Text> values,
                Context context) throws IOException, InterruptedException {

            List<SiteConsumption> sites = new ArrayList<>();

            for (Text value : values) {
                String[] fields = value.toString().split(",", -1);

                if (fields.length != 2) {
                    context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                    continue;
                }

                try {
                    sites.add(new SiteConsumption(
                            fields[0],
                            Double.parseDouble(fields[1])
                    ));
                } catch (NumberFormatException e) {
                    context.getCounter(DataCounters.MALFORMED_ROWS).increment(1);
                }
            }

            Collections.sort(sites,
                    Comparator.comparingDouble(SiteConsumption::getTotal)
                            .reversed()
                            .thenComparing(SiteConsumption::getSite));

            int rank = 1;

            for (SiteConsumption site : sites) {
                if (rank > 10) {
                    break;
                }

                String result = String.format(
                        Locale.ROOT,
                        "%d,%s,%.6f",
                        rank,
                        site.getSite(),
                        site.getTotal()
                );

                context.write(new Text(result), new Text(""));
                rank++;
            }
        }
    }

    // Simple class to hold site consumption.
    public static class SiteConsumption {

        private final String site;
        private final double total;

        public SiteConsumption(String site, double total) {
            this.site = site;
            this.total = total;
        }

        public String getSite() {
            return site;
        }

        public double getTotal() {
            return total;
        }
    }

    
    public static void main(String[] args) throws Exception {

        if (args.length != 4) {
            System.err.println(
                    "Usage: J3Top10Annual <J1_input> <temporary_output> <final_output> <year>"
            );
            System.exit(2);
        }

        String input = args[0];
        String temporaryOutput = args[1];
        String finalOutput = args[2];
        int selectedYear = Integer.parseInt(args[3]);

        Configuration configuration = new Configuration();

        // JOB 1: Annual totals
        Job annualJob = Job.getInstance(
                configuration,
                "J3 - Calculate Annual Consumption"
        );

        annualJob.setJarByClass(J3Top10Annual.class);
        annualJob.setMapperClass(AnnualMapper.class);
        annualJob.setReducerClass(AnnualReducer.class);

        annualJob.setMapOutputKeyClass(Text.class);
        annualJob.setMapOutputValueClass(Text.class);
        annualJob.setOutputKeyClass(Text.class);
        annualJob.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(annualJob, new Path(input));
        FileOutputFormat.setOutputPath(annualJob, new Path(temporaryOutput));

        if (!annualJob.waitForCompletion(true)) {
            System.exit(1);
        }

        // JOB 2: Top 10 for selected year
        Configuration rankingConfiguration = new Configuration();
        rankingConfiguration.setInt("j3.selected.year", selectedYear);

        Job rankingJob = Job.getInstance(
                rankingConfiguration,
                "J3 - Top 10 Annual Consumption"
        );

        rankingJob.setJarByClass(J3Top10Annual.class);
        rankingJob.setMapperClass(RankingMapper.class);
        rankingJob.setReducerClass(RankingReducer.class);

        rankingJob.setMapOutputKeyClass(Text.class);
        rankingJob.setMapOutputValueClass(Text.class);
        rankingJob.setOutputKeyClass(Text.class);
        rankingJob.setOutputValueClass(Text.class);

        FileInputFormat.addInputPath(
                rankingJob,
                new Path(temporaryOutput)
        );

        FileOutputFormat.setOutputPath(
                rankingJob,
                new Path(finalOutput)
        );

        System.exit(rankingJob.waitForCompletion(true) ? 0 : 1);
    }

}
