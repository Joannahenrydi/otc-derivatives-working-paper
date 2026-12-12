# Replication

The public code snapshot shares the private research baseline recorded in experiment_manifest.json. In the standalone public repository the research code is under replication/. Acquire the archives described in real_data/README.md while respecting the source terms. The publication does not grant rights to third-party inputs. Use the baseline commands and run the test suite after rebuilding generated inputs. To rebuild the publication figures, pass the baseline directory followed by the FRED ZIP, stock JSON and Cboe EOD ZIP to scripts/generate_figures.py. Run scripts/assemble.py then compile each TeX entry point with latexmk -pdf. Run scripts/validate_figures.py to check the figure inventory and resolution. The supplied source archive includes the vector assets needed for an offline LaTeX build. TeX source and the paper can be inspected without access to the private repository.

All rights reserved by Joannahenrydi for the paper and original figures. Third-party materials remain subject to their respective terms.
3.13.3 (main, Apr  8 2025, 13:54:08) [Clang 16.0.0 (clang-1600.0.26.6)] 3.11.2 2.3.3 2.5.3 1.18.1
