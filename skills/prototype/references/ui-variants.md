# UI variants on one route

- Mount the variants in the existing page where the design would live, keeping its surrounding layout and swapping only the part in question. A variant on an empty route looks fine in isolation and hides how it fits real density. Add a route, by the project's routing convention and with `prototype` in its path, only when no existing page could host the design.
- Use representative fixtures. Stub service calls and writes across the whole mounted page, including its loaders.
- Select the variant with a URL search parameter, `?variant=<key>`, so a reload keeps it and each variant has a link. Default a missing or unknown key to the first variant.
- Build three variants unless the user names a number. Vary what the question asks about. For open-ended layout exploration, make the structures far apart and away from the usual defaults, and give each variant its own component and layout, sharing only small parts.
- Add one switcher, a bar fixed to the bottom of the viewport with previous, the current variant's key and name, and next. It goes through the project's router and changes only `variant` in the current URL, so existing filters survive a switch. The left and right arrow keys cycle too. Leave modified or already-handled events, and arrow keys the focused control uses, alone. Style the bar apart from the page so it is not read as part of the design.
