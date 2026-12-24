
package com.energybigdata;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.time.format.ResolverStyle;

import org.apache.hadoop.mapreduce.TaskAttemptContext;

public final class EnergyRecord {

    public enum DataCounters {
        HEADER_ROWS,
        MALFORMED_ROWS,
        INVALID_MEASUREMENTS,
        VALID_MEASUREMENTS
    }

    private static final DateTimeFormatter TIMESTAMP_FORMAT =
        DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm:ss")
            .withResolverStyle(ResolverStyle.STRICT);

    public final LocalDateTime timestamp;
    public final String site;
    public final double energyKwh;

    private EnergyRecord(LocalDateTime timestamp,
                         String site,
                         double energyKwh) {
        this.timestamp = timestamp;
        this.site = site;
        this.energyKwh = energyKwh;
    }

    public static EnergyRecord parse(
            String input,
            TaskAttemptContext context) {

        String line = input.trim();

        // Accept both CSV headers.
        if (line.equals("timestamp,site,consumption_kwh")
                || line.equals("timestamp,client,energy_kwh")) {

            context.getCounter(DataCounters.HEADER_ROWS)
                   .increment(1);
            return null;
        }

        String[] fields = line.split(",", -1);

        // Exactly three columns are required.
        if (fields.length != 3) {
            context.getCounter(DataCounters.MALFORMED_ROWS)
                   .increment(1);
            return null;
        }

        String site = fields[1].trim();

        if (site.isEmpty()) {
            context.getCounter(DataCounters.MALFORMED_ROWS)
                   .increment(1);
            return null;
        }

        LocalDateTime timestamp;

        try {
            timestamp = LocalDateTime.parse(
                fields[0].trim(),
                TIMESTAMP_FORMAT
            );
        } catch (DateTimeParseException e) {
            context.getCounter(DataCounters.MALFORMED_ROWS)
                   .increment(1);
            return null;
        }

        double energy;

        try {
            energy = Double.parseDouble(fields[2].trim());

            if (!Double.isFinite(energy) || energy < 0) {
                context.getCounter(
                    DataCounters.INVALID_MEASUREMENTS
                ).increment(1);

                return null;
            }

        } catch (NumberFormatException e) {
            context.getCounter(
                DataCounters.INVALID_MEASUREMENTS
            ).increment(1);

            return null;
        }

        context.getCounter(DataCounters.VALID_MEASUREMENTS)
               .increment(1);

        return new EnergyRecord(timestamp, site, energy);
    }
}
