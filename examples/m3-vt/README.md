<!-- SPDX-License-Identifier: Apache-2.0 -->
# Local FROST example

Pass one already loaded Observation only after authenticating the source and checking the exact Datastream, FeatureOfInterest, Celsius unit and grant. Use the phenomenon time. Intervals and missing, stale or future values are held. This example never follows service links. Apply calibration, uncertainty and lineage checks downstream.

Run `python3 check.py` with JDK 21 to exercise the policy against tiny test doubles. For an additional byte-for-byte source check, pass the path to a local [pinned checkout](https://github.com/FraunhoferIOSB/FROST-Client/tree/d9e1795ae5cfb492e75a521f4195542e0e0006bf) as the sole argument. The checks never install dependencies or contact a service. SDK integration and real input quality require separate qualification.
