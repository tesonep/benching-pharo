| Suite | Benchmark | Unit | pharo-10 avg | pharo-10 stddev | pharo-12 avg | pharo-12 stddev | pharo-12 speedup |
|---|---|---|---:|---:|---:|---:|---:|
| Bloc | BoidsSkyCase | ms | 592.67 | 21.96 | 521.00 | 80.49 | 1.14x |
| Bloc | BoxWindmillBlocCase | ms | 543.67 | 83.85 | 567.33 | 53.75 | 0.96x |
| Cormas | VeritasCormas | ms | 32,743.33 | 13,472.12 | 29,304.00 | 346.69 | 1.12x |
| Empty | ImageLoading | ms | 366.67 | 15.83 | 354.00 | 26.08 | 1.04x |
| HoneyGinger | VeritasHoneyGinger | ms | 22,418.00 | 434.40 | 22,799.33 | 652.43 | 0.98x |
| Microdown | VeritasMicrodown | ms | 2,189.67 | 98.45 | 2,068.67 | 88.31 | 1.06x |
| PharoCore | Kernel-Extended-Tests | ms | 6,000.33 | 499.89 | 7,261.33 | 352.38 | 0.83x |
| PharoCore | Kernel-Tests | ms | 15,602.33 | 677.56 | 15,497.00 | 508.87 | 1.01x |
| PharoCore | OpalCompiler-Tests | ms | 3,122.33 | 115.06 | 3,095.67 | 151.72 | 1.01x |
| PharoCore | ThreadedFFI-Tests | ms | 538.00 | 84.54 | 643.00 | 50.86 | 0.84x |

speedup = pharo-10 avg / VM avg (> 1 means faster than pharo-10).
