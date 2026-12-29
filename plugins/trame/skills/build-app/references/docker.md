# The Docker image

One trame process has one state, which all its browsers share. So the image starts a process per browser session:

```text
browser -> Apache :8080 -> the page (static files)
                        -> /paraview: wslink's launcher, which starts my-app on a free port
                        -> /proxy: the websocket, to the process of that session
```

- `Dockerfile`: Ubuntu with its own Python, the locked dependencies, VTK's browser build, the page, then the app
- `docker/launcher.json`: the command per session, the ports, and so the most sessions (100)
- `docker/apache.conf`: the routes
- `docker/forward_logs.py`: copies the output of the sessions to `docker logs`
- `docker/start.sh`: starts them all

Build and run: `docker build -t my-app .` and `docker run --rm -p 8080:8080 my-app`.

For one user, or people who should see the same thing, skip all this and run `my-app --server --host 0.0.0.0`.

## Why it is like this

- **Not Kitware's `kitware/trame` image**: it brings the same parts, but on an older Ubuntu and without regular rebuilds. The parts here are few and easy to keep current.
- **No OpenGL**: the browser draws. Only `libx11-6` is needed, as VTK crashes without it. An app that draws on the server also needs `libegl1` or `libosmesa6`.
- **VTK's browser build is in the image**, or every container downloads it at its first session. Only the 32-bit archive is real; the other files are emptied to save space, as they are only checked for.
- **`docker logs` shows each session's output**, tracebacks included, with its session id in front: `docker logs <container> 2>&1 | grep <id>` follows one. The launcher can only write that output to a file, in `/home/app/run/logs`, so `forward_logs.py` follows those files. Apache's errors go to `docker logs` too; the launcher's own log stays in `launcherLog.log` there. trame prints each session's secret, so keep the logs private.
- **`ready_line`** in `launcher.json` has to match what trame prints, `App running at`. Without a match, every session times out.
- **The splash screen, title and icon are written into the page at build time**, as Apache serves the page and not the app: see [splash.md](splash.md). The same page serves every session, so its theme is the default at build time, not `MY_APP_DEFAULT_THEME` of the container.
- **Layers run from what changes least to most**, so that a code change uploads little.

## Decide per app

- **Memory**: a session is a whole Python process, a few hundred MB with VTK. Size the host and `port_range` to that.
- **CPU limits**: NumPy starts a thread per core of the host, also when the container may use fewer; the session then stalls for most of the time. Set `OPENBLAS_NUM_THREADS` to the limit. VTK's wheel uses one thread, unless you choose another backend.
- **Access**: there is no login. Put a proxy with a login and HTTPS in front of a public app.
- **Uploads**: lower `WSLINK_MAX_AUTHENTICATED_MSG_SIZE`, which allows 4 GB.
- **The packages layer** is rebuilt at every change of `uv.lock`, development tools included. If that costs too much, export the runtime requirements in a stage of their own (`uv export --no-dev --no-emit-project`) and install from those.

Test the image in a browser, not only that it starts: the page, the launcher, the websocket and the browser build can each fail alone.
