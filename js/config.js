/*
 * Site configuration.
 * Fill these in from your Supabase project (Settings → API).
 * The anon key is safe to expose in the browser: the waitlist table only
 * allows inserts from anonymous users (see /supabase/schema.sql).
 */
window.AMARU_CONFIG = {
  supabaseUrl: "",      // e.g. "https://abcdefgh.supabase.co"  [PLACEHOLDER]
  supabaseAnonKey: "",  // public anon key                      [PLACEHOLDER]
  defaultLocale: "en",
  currency: "EUR",

  // Social links for the footer. Leave one empty ("") to hide its icon.
  instagram: "https://instagram.com/[PLACEHOLDER]",
  tiktok: "https://tiktok.com/@[PLACEHOLDER]",
  pinterest: "https://pinterest.com/[PLACEHOLDER]",
  whatsapp: "https://wa.me/[PLACEHOLDER]",
  email: "hello@[PLACEHOLDER].com",

  /*
   * Opening film on the home page: like an Apple TV screensaver, it moves from one
   * landscape to the next. Each clip plays at most `end` seconds of footage (12 s by
   * default), slowed to `rate` (0.7 by default), then fades into the next.
   * Free stock footage from Pexels / Pixabay (free for commercial use; check each
   * licence before launch). For launch, replace with your own compressed copies.
   */
  film: [
    {
      src: "https://videos.pexels.com/video-files/34697024/14706325_2560_1440_30fps.mp4",
      credit: "Misty mountain jungle — Pexels",
    },
    {
      // Frailejones in the páramo. Stops at 3 s, before a person walks into the frame.
      src: "https://videos.pexels.com/video-files/19420800/19420800-uhd_2560_1440_30fps.mp4",
      end: 3,
      rate: 0.45,
      credit: "Páramo with frailejones — Israel Otavalo, Pexels",
    },
    {
      src: "https://videos.pexels.com/video-files/26965181/12038294_2560_1440_24fps.mp4",
      credit: "Dawn on a jungle river, Colombian Amazon — Julián Armando Santos, Pexels",
    },
    {
      // Stops before people appear on the beach.
      src: "https://videos.pexels.com/video-files/36915186/15638335_1920_1080_30fps.mp4",
      end: 12,
      credit: "Tayrona National Park — Tom&flor, Pexels",
    },
    {
      src: "https://videos.pexels.com/video-files/4999945/4999945-uhd_2560_1440_30fps.mp4",
      credit: "Mist over the Colombian mountains — César A. Ramírez Vallejo, Pexels",
    },
    {
      src: "https://cdn.pixabay.com/video/2023/05/09/162374-825301063_medium.mp4",
      credit: "Clouds over the Colombian Andes — Traphitho, Pixabay",
    },
  ],
};
