// SPDX-License-Identifier: Apache-2.0
import de.fraunhofer.iosb.ilt.sta.model.Observation;
import java.time.Duration;
import java.time.Instant;
import java.util.Optional;

/** Accept one point observation from a prebound Celsius datastream and feature. */
public final class Thermometer {
    private Thermometer() { }

    /** The event time remains the original phenomenon time. */
    public record Sample(Instant observed, double celsius) { }

    /** Bind the stream, feature and Celsius unit at enrollment. Never dereference service links. */
    public static Optional<Sample> read(boolean authorizedBinding, Observation row,
                                        Instant now, Duration ttl) {
        if (!authorizedBinding || row == null || now == null || ttl == null || !ttl.isPositive()) {
            return Optional.empty();
        }
        var time = row.getPhenomenonTime();
        if (time == null || time.isInterval() || time.getAsDateTime() == null) {
            return Optional.empty();
        }
        Instant observed = time.getAsDateTime().toInstant();
        if (observed.isAfter(now) || Duration.between(observed, now).compareTo(ttl) >= 0
                || !(row.getResult() instanceof Number number)) {
            return Optional.empty();
        }
        double value = number.doubleValue();
        return value >= -100 && value <= 150
                ? Optional.of(new Sample(observed, value)) : Optional.empty();
    }
}
