{{flutter_js}}
{{flutter_build_config}}

// Yedek yazı tipleri Google sunucuları yerine uygulamanın kendi web/fonts klasöründen yüklenir
_flutter.loader.load({
  config: {
    fontFallbackBaseUrl: "fonts/",
  },
});
