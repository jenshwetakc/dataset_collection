# Debugging annotation IDs

Start with the page and state prefix in the JSON annotation's `semantic` field. For notification dialogs, look for `/popup/`. For detail screenshots, look for `/screenshots/`. For review controls, look for `/ratings_reviews/review_XXX/`. Collections are `/collection_N/` followed by the app package name. Some legacy shared rows use class-based seeds; their final index still makes them unique.

Do not remove parent-child overlap blindly: a dialog intentionally contains inputs, buttons and icons; a filled icon-and-text button intentionally contains its icon. Unwanted overlap is between unrelated elements or between an active modal and annotated background content.

`playStoreAnnotationDebug()` exposes `parent`, `skipped`, bounds and IDs. Use the supplied debug CLI to export this data. The common renderer remains authoritative for visible-object clipping and profile filtering.

Static `data-semantic` seeds can repeat in reusable fragments. The initialization script prefixes scope and adds an index before capture. If IDs are not scoped, check that JavaScript ran: `window.playStoreSemanticsReady` must be `true`.
