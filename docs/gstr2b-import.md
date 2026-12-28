# GSTR-2B import — unverified with real files

GSTN confirms that GSTR-2B can be downloaded in Excel and JSON, and includes
B2B, amendments, notes, ISD, import and ITC availability information.
See https://tutorial.gst.gov.in/userguide/returns/Manual_gstr2b.htm and
https://tutorial.gst.gov.in/userguide/returns/FAQ_gstr2b.htm.

The current experimental inventory accepts a synthetic data-object envelope
and retains raw B2B supplier objects. It is not a verified GSTN schema,
not a complete importer and not yet connected to reconciliation. Other tables
are listed as unsupported; they must not be silently omitted from a filing
decision. No real GSTN files have been tested.

Before release: validate actual JSON and workbook versions against anonymized
samples; map notes, amendments, ISD, imports, IMS and ITC status without
assuming eligibility. Retain source provenance and reject unknown layouts.
