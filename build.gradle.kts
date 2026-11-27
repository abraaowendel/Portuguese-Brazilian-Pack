plugins {
    java
    id("org.jetbrains.intellij.platform") version "2.20.1"
}

group = "org.ptbr.independent"
version = providers.gradleProperty("pluginVersion").get()

repositories {
    mavenCentral()
    intellijPlatform { defaultRepositories() }
}

dependencies {
    intellijPlatform {
        val localIde = providers.gradleProperty("localIdePath")
        if (localIde.isPresent) local(localIde.get()) else intellijIdea("2026.3.0.1")
        pluginVerifier()
        zipSigner()
    }
}

java { sourceCompatibility = JavaVersion.VERSION_25; targetCompatibility = JavaVersion.VERSION_25 }

intellijPlatform {
    buildSearchableOptions = false
    pluginConfiguration { ideaVersion { sinceBuild = "263"; untilBuild = "263.*" } }
    pluginVerification {
        ides {
            val localIde = providers.gradleProperty("localIdePath")
            if (localIde.isPresent) local(file(localIde.get())) else current()
        }
    }
}

val verifyTranslations by tasks.registering(Exec::class) {
    commandLine(providers.environmentVariable("PYTHON").getOrElse("python"), "tools/verify_release.py")
}
tasks.processResources { dependsOn(verifyTranslations) }
tasks.jar {
    isPreserveFileTimestamps = false
    isReproducibleFileOrder = true
    from("LICENSE") { into("META-INF") }
    from("NOTICE") { into("META-INF") }
    from("licenses") { into("META-INF/licenses") }
}

tasks.withType<AbstractArchiveTask>().configureEach {
    isPreserveFileTimestamps = false
    isReproducibleFileOrder = true
}
