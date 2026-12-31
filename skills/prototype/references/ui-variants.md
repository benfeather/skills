# UI variants on one route

The user flips between variants in the running app and reacts to them.

- Mount the variants in the existing page where the design would live. Keep that page's data loading, authentication and surrounding layout, and swap only the part in question. A variant on an empty route looks fine in isolation and hides how it fits real data and density. Add a route, by the project's routing convention and with `prototype` in its path, only when no existing page could host the design.
- Select the variant with a URL search parameter, `?variant=<key>`, so a reload keeps it and each variant has a link.
- Build three variants unless the user names a number. Make them differ in structure, meaning layout, information hierarchy or primary action, and not only in colour or copy. Start away from the most common layout for this kind of page and keep the variants far from each other, since close variants give the user nothing to choose between. Give each variant its own component and layout, sharing only small parts.
- Add one switcher, a bar fixed to the bottom of the viewport with previous, the current variant's key and name, and next. It changes the search parameter through the project's router. The left and right arrow keys cycle too, except while focus is in an input, a textarea or a contenteditable element. Style it apart from the page so it is not read as part of the design.
- Variants read real data and write nothing.
