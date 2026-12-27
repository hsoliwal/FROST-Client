# SPDX-License-Identifier: Apache-2.0
"""Deterministic offline checks for FraunhoferIOSB/FROST-Client at d9e1795ae5cfb492e75a521f4195542e0e0006bf."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
import sys

HERE = Path(__file__).resolve().parent
PINNED = {
    "src/main/java/de/fraunhofer/iosb/ilt/sta/model/Observation.java": "a640a1bf13ad0bf10f581ec23f0f61a49a72ae147f6b71f02b8ba138183f8173",
    "src/main/java/de/fraunhofer/iosb/ilt/sta/model/TimeObject.java": "5c673d7ffe705f25005deb3925454d43a6c5fdfc6368fd804f84ccb6bce95ba5"
}

if len(sys.argv) > 2:
    raise SystemExit("Expected at most one local source root")
root = Path(sys.argv[1]) if len(sys.argv) == 2 else None
if root:
    for path, digest in PINNED.items():
        if sha256((root / path).read_bytes()).hexdigest() != digest:
            raise SystemExit("SDK file changed, review required for " + path)
    print("Pinned source match", len(PINNED))

with TemporaryDirectory() as tmp:
    work = Path(tmp)
    doubles = {
        "TimeObject.java": """package de.fraunhofer.iosb.ilt.sta.model;
public record TimeObject(java.time.ZonedDateTime getAsDateTime, boolean isInterval) {}""",
        "Observation.java": """package de.fraunhofer.iosb.ilt.sta.model;
public record Observation(Object getResult, TimeObject getPhenomenonTime) {}""",
        "Check.java": """
import de.fraunhofer.iosb.ilt.sta.model.*;
import java.time.*;
class Check {
    public static void main(String[] args) {
        Instant now = Instant.EPOCH;
        Duration ttl = Duration.ofSeconds(2);
        var time = new TimeObject(now.minusSeconds(1).atZone(ZoneOffset.UTC), false);
        var row = new Observation(20.5, time);
        var sample = Thermometer.read(true, row, now, ttl).orElseThrow();
        assert sample.celsius() == 20.5 && sample.observed().equals(now.minusSeconds(1));
        assert Thermometer.read(false, row, now, ttl).isEmpty();
        assert Thermometer.read(true, row, now.plusSeconds(1), ttl).isEmpty();
        assert Thermometer.read(true, row, now.minusSeconds(2), ttl).isEmpty();
        var interval = new TimeObject(null, true);
        assert Thermometer.read(true, new Observation(20, interval), now, ttl).isEmpty();
        for (Object value : new Object[]{"20", null, Double.NaN, -101, 151}) {
            assert Thermometer.read(true, new Observation(value, time), now, ttl).isEmpty();
        }
    }
}"""
    }
    for name, source in doubles.items():
        (work / name).write_text(source, encoding="utf-8")
    run(["java", "-XX:-UsePerfData", "-m", "jdk.compiler/com.sun.tools.javac.Main",
         "-d", work, *HERE.glob("*.java"), *work.glob("*.java")], check=True)
    run(["java", "-XX:-UsePerfData", "-ea", "-cp", work, "Check"], check=True)
    print("Host checks passed")
