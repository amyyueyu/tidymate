# Security architecture
- Restrict profile writes through column grants; only server scoring functions may change gamification fields.
- Keep legacy progress reward calls as fixed-reward wrappers so published clients cannot choose reward amounts.
- Email processing accepts managed cron authorization or the existing server-only scheduler credential; never authorize it with user tokens.
- Restrict storage listing and writes to owner folders while preserving public image delivery until a privacy migration is approved.