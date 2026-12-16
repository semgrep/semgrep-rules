class Session {
    // ruleid: y2038-int-time-field
    private int createdAt;
    // ruleid: y2038-int-time-field
    int expiresAt = 0;
    // ruleid: y2038-int-time-field
    public Integer lastLoginTs;
    // ruleid: y2038-int-time-field
    private int unixTimestamp;

    // ok: y2038-int-time-field
    private long updatedAt;
    // ok: y2038-int-time-field
    private int status;
    // ok: y2038-int-time-field
    private int retryCount;
    // ok: y2038-int-time-field
    private static final int DAYS_UNTIL_EXPIRATION = 4;
    // ok: y2038-int-time-field
    private int sessionTimeoutTs;
    // ok: y2038-int-time-field
    private int lengthAt;
    // ok: y2038-int-time-field
    private int spendTime;
    // ruleid: y2038-int-time-field
    private int sessionCreatedAt;
    // ok: y2038-int-time-field
    private int currentEpoch;

    void parse() {
        // ok: y2038-int-time-field
        int startAt = 0;
        // ok: y2038-int-time-field
        int timestampStart = 1;
    }
}
