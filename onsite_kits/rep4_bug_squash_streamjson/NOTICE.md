# Notice

`streamjson` was written for this practice kit. Its design (a pull reader and a
push writer that track a JSONPath, `Options` for name matching, adapters
looked up by type, deferred property names, `serialize_nulls`) follows Square's
Moshi library for Java and Kotlin, which is licensed under Apache-2.0. No Moshi
code is included. Several tests in `tests/test_reader_path.py` and
`tests/test_writer_path.py` are Python translations of the cases in Moshi's
`JsonReaderPathTest` and `JsonWriterPathTest`.
