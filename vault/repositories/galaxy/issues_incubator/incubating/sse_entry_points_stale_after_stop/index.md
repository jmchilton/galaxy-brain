# With SSE updates on, a stopped interactive tool stays listed until reload

With `enable_sse_updates`, an interactive tool stopped from another tab, by the API, or by its job ending stays in the Interactive Tools panel and list until the page reloads, because only `configure_entry_points` pushes `entry_point_update`.
