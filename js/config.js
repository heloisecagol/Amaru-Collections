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
   * Opening film on the home page: played in order, slowed down, on a loop.
   * Free stock footage from Pexels / Pixabay (free for commercial use; check
   * each licence before launch). Phones only load the first clip.
   * For launch, replace with your own compressed copies in assets/film/.
   */
  film: [
    {
      src: "https://videos.pexels.com/video-files/4999945/4999945-uhd_2560_1440_30fps.mp4",
      credit: "Mist over the Colombian mountains — César A. Ramírez Vallejo, Pexels",
    },
    {
      src: "https://videos.pexels.com/video-files/34697024/14706325_2560_1440_30fps.mp4",
      credit: "Misty mountain jungle — Pexels",
    },
    {
      src: "https://videos.pexels.com/video-files/26965181/12038294_2560_1440_24fps.mp4",
      credit: "Dawn on a jungle river, Colombian Amazon — Julián Armando Santos, Pexels",
    },
    {
      // Stops at 15 s, before people appear on the beach.
      src: "https://videos.pexels.com/video-files/36915186/15638335_1920_1080_30fps.mp4",
      end: 15,
      credit: "Tayrona National Park — Tom&flor, Pexels",
    },
    {
      src: "https://cdn.pixabay.com/video/2023/05/09/162374-825301063_medium.mp4",
      credit: "Clouds over the Colombian Andes — Traphitho, Pixabay",
    },
  ],
};
