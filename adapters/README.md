# Data Broker Adapter Catalog
# Each YAML file describes one data broker's opt-out process.
# The backend syncs these on startup and the worker uses them to execute removals.
#
# Adapter types:
#   url_form    - POST/GET to a URL with mapped fields
#   email       - Send a removal request email (manual follow-up)
#   manual      - No automation; user must visit the opt-out URL manually
#
# Field mapping keys: full_name, email, phones, addresses, date_of_birth, ssn_last4