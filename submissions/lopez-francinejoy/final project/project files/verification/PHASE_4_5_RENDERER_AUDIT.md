# Renderer Audit

Native Matplotlib and OpenGL each passed three switches with window resize and camera reset. OpenGL returned a non-null framebuffer each time. Shared arrow geometry and clean window closure passed. High-DPI picking, mouse pan and rotation, and graphics resource disposal remain open.
