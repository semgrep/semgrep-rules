import java.time.Instant;

class Demo {
    void f(Instant instant, java.util.Date date, java.time.ZonedDateTime zdt) {
        // ruleid: y2038-int-cast-epoch
        int a = (int) (System.currentTimeMillis() / 1000);
        // ruleid: y2038-int-cast-epoch
        int b = (int) instant.getEpochSecond();
        // ruleid: y2038-int-cast-epoch
        int c = (int) (date.getTime() / 1000L);
        // ruleid: y2038-int-cast-epoch
        int d = Math.toIntExact(zdt.toEpochSecond());

        // ok: y2038-int-cast-epoch
        long e = System.currentTimeMillis() / 1000;
        // ok: y2038-int-cast-epoch
        int f = (int) (elapsedMillis / 1000);
        // ok: y2038-int-cast-epoch
        int g = (int) list.size();
        // ok: y2038-int-cast-epoch
        int seed = (int) System.currentTimeMillis();
        // ok: y2038-int-cast-epoch
        int took = (int) ((System.currentTimeMillis() - start) / 1000);
        // ok: y2038-int-cast-epoch
        int secs = (int) TimeUnit.MILLISECONDS.toSeconds(timeoutMs);
        // ruleid: y2038-int-cast-epoch
        int now = ((int) (System.currentTimeMillis() / 1000)) + offset;
    }
}
