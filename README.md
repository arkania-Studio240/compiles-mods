# ZIP to MOD Compiler

A GitHub Actions workflow that builds a Minecraft mod project from a ZIP and publishes the resulting `.jar` as a downloadable Actions artifact.

## Current support

- Gradle projects that include the Gradle Wrapper (`gradlew`).
- Fabric projects, including Minecraft 1.20.1, when their Gradle build is configured correctly.
- Java 17 or Java 21 (select at workflow launch).
- Other Gradle-based loaders may work, but have not been separately validated.

> This workflow does not turn arbitrary ZIP files or compiled `.jar` files into mods. The ZIP must contain the **source project** and its Gradle wrapper.

## How to use

1. Upload your Minecraft mod project ZIP to this repository at `input/project.zip`.
2. Commit and push the file.
3. Open the repository's **Actions** tab.
4. Select **ZIP to MOD Compiler**.
5. Press **Run workflow**.
6. Choose Java 17 or 21 and leave the Gradle task as `build` unless your project needs another task.
7. When the run finishes, open its summary and download **Compiled-Minecraft-Mod**.

## Expected ZIP contents

The ZIP should contain a Gradle project, for example:

```text
MyMod/
├── gradlew
├── gradlew.bat
├── gradle/
│   └── wrapper/
├── settings.gradle
├── build.gradle
├── gradle.properties
└── src/
    └── main/
```

The workflow locates the folder containing `gradlew` and `build.gradle` (or `build.gradle.kts`).

## Important security note

A Gradle build executes code from the project. Only compile ZIP files you created or trust. Do not use this workflow to build unknown projects. GitHub-hosted runners are temporary, but malicious build scripts can still access the workflow environment while the job is running.

## Troubleshooting

- **No Gradle wrapper:** include `gradlew` and the `gradle/wrapper` directory in the ZIP.
- **Wrong Java version:** rerun the workflow with Java 17 or 21 as required by the project.
- **No JAR found:** check the Gradle log and confirm the project produces a JAR under `build/libs`.
- **Dependency or plugin errors:** these are project build errors, not ZIP extraction errors.

## License

MIT. See [LICENSE](LICENSE).
