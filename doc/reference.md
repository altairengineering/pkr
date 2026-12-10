# Orders of precedence

## Meta
Meta(s) are values passed to the kard during creation or update. They are available in templating context. They can come from different sources and will be merged when applicable (dictionnaries and lists).

Meta(s) follow this order of precedence (most important to lower):
 * command line `extra` (--extra)
 * command line `meta` file (--meta)
 * extensions `setup` method
 * driver `get_meta` method
 * features file
 * features `import` directive
 * environment
 * environment `import` directive

Explicit values saved in a kard's `meta.yml` take precedence over values detected by extensions when regenerating configuration with `pkr kard make`.

## Second level of templating

Meta(s) are computed in the Kard object from different source(s). The meta values can themselves be `Jinja` templates (See [Test files](../test/files/path1/env/dev/env.yml)).

This feature is intended to be use to limit number of top-level metas to be provided into the kard by providing another level of indirection.

Environment defines a top-level value (with a default) for the whole product (`.deployment_url` for example).

Some backend service needs this url in config, but only when deployed within this environment.

Service config file:
```
[api]
get_url = {{ .service_name.get_url }}
```

Environment file:
```
default_meta:
  deployment_url: http://dummy/
  service_name:
    get_url: '{{ deployment_url }}'
```

> **WARNING**: When using templating over complex types (list, dict), deep merge is not handled.

## Features
When creating a kard, you have several ways to provide `features`. Those will be loaded either as plugins (python code) or add-ins files from the environment.

The order of evaluation is :
 * features from `import` children
 * features from env file
 * features from meta file (passed in args)
 * features from args

# Usage

## From CLI

```
pkr <command>
```

## From API

Usage of `pkr` objects (Kard) from python code is possible but API of those objects is subject to change in future releases.

Please pin pkr version in that case.

# Container files description

## Version 1

```yaml
containers:
    <container_name>:
        dockerfile: <path_to_dockerfile>
        requires:
          <src_path_on_host>:
            dst: <dst_path_in_docker_context>
            template: <true|false> # Optional, default to false
            exclude:
              - <file_or_dir_to_exclude>
```

## Version 2

```yaml
containers:
  <container_name>:
    build:
      subfolder: <path_to_docker_context>
      dockerfile: <path_to_dockerfile_relative_to_context>
      requires:
        - src: <src_path_on_host>
          dst: <dst_path_in_docker_context>
          template: <true|false> # Optional, default to false
          exclude:
            - <file_or_dir_to_exclude>
    run:
      subfolder: <path_to_docker_mount_path>
      requires:
        - src: <src_path_on_host>
          dst: <dst_path_in_docker_context>
          template: <true|false> # Optional, default to false
          exclude:
            - <file_or_dir_to_exclude>
```