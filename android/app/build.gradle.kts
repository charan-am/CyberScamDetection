plugins {
    id("com.android.application")
}

android {
    namespace = "com.charanam.cyberscamdetection"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.charanam.cyberscamdetection"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            // Release builds must use HTTPS: no cleartext exceptions.
            manifestPlaceholders["usesCleartextTraffic"] = "false"
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
