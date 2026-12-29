# The VTK MCP server

[Kitware/vtk-mcp](https://github.com/Kitware/vtk-mcp) answers questions about VTK's API and checks Python code against it, from data extracted from VTK. The owner adds it, as it runs other people's code on their machine. This plugin does not start it: wherever the server isn't running, every session would begin with a failed connection.

With Docker or Podman, which has the data included:

```console
docker run -d --rm -p 127.0.0.1:8000:8000 --name vtk-mcp ghcr.io/kitware/vtk-mcp/vtk-mcp:latest
claude mcp add --transport http --scope user vtk http://localhost:8000/mcp
```

Without, after installing it as its README says (its parts are on GitHub, not on PyPI):

```console
claude mcp add --scope user vtk -- vtk-mcp --vtk-version 9.6.1
```

- Name the VTK version: without `--vtk-version` it uses 9.3.0. It downloads the data for that version from `ghcr.io`, which exists for some versions only. `vtk_version_info` says which one it has.
- When that is older than the project's VTK, a class or method it does not know may still exist: check the installed version.
- Searching the documentation and examples by meaning is off unless `VTK_MCP_ENABLE_RETRIEVAL=true`.
