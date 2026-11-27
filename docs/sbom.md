# SBOM — Software Bill of Materials (V2.3.0P1T10)

Collected offline from extracted filenames and binary strings. Versioned entries are
filename-verified; entries marked "(pending)" need MANIFEST/strings-level extraction.

## System layer

| Component | Version | Evidence |
|---|---|---|
| Linux kernel | 4.1.25 (SMP aarch64) | version banner + IKCONFIG |
| U-Boot | 2016.01-rc3 (2022-11-29) | version banner |
| glibc | 2.26 | libc-2.26.so family |
| Toolchain | gcc 5.3.1 / Buildroot 2017.05-svn2186 | version banner |

## Java / OSGi (Apache Felix container)

| Component | Version |
|---|---|
| Apache Felix framework (felix.jar) | (pending) |
| org.apache.felix.bundlerepository | 2.0.6 |
| org.apache.felix.configadmin | 1.8.8 |
| org.apache.felix.eventadmin | 1.4.6 |
| org.apache.felix.framework.security | 2.4.0 |
| org.apache.felix.gogo.command / runtime | 0.16.0 / 0.16.2 |
| org.apache.felix.http.jetty | 2.2.0 |
| org.apache.felix.log | 1.0.1 and 1.2.2 (both present) |

## Third-party libraries (Java)

| Component | Version | Note |
|---|---|---|
| Eclipse Californium (CoAP) | 2.0.0-M3 | milestone pre-release; CoAP attack surface |
| Californium element-connector | 2.0.0-M3 | |
| Apache httpcore | 4.4.6 | |
| commons-net | 3.6 | |
| jsoup | 1.13.1 | |
| Eclipse Paho MQTT v3 | 1.1.1 | |
| JSON | 20160212 / 20180130 / org.json_1.8 | three versions coexist |

## Vendor / carrier proprietary (closed source)

- `com.chinamobile.smartgateway(_3.0.0)`, andlink, cmiot.sharedata, cmccdpi (DPI
  monitoring), cmcc.wuyougateway, cmcc.hy.speedtest — multiple province-specific variants
- `com.zte.smartgateway.security_1.0.0`
- ZTE platform native libraries (libcmapi/libcfapi/libcharon/strongswan family, etc.)
  — versions (pending)

## Kernel security mechanisms (IKCONFIG-verified)

| Mechanism | Status |
|---|---|
| Mandatory access control (SELinux/AppArmor/Smack) | **none** (DEFAULT_SECURITY_DAC) |
| Crypto algorithm self-tests | **disabled** (CRYPTO_MANAGER_DISABLE_TESTS=y) |
| AES/ECB/CBC (software) | enabled |
| RSA public-key algorithm | enabled |
| HW crypto engine | framework enabled; no dedicated driver node found |

## Advisory cross-check note

Known CVEs for the versioned third-party components above (Californium 2.0.0-M3,
jsoup 1.13.1, httpcore 4.4.6, commons-net 3.6, Paho 1.1.1, glibc 2.26) should be
checked against the respective project security advisories. Applicability on this
device additionally depends on whether the vulnerable code path is reachable —
component presence alone is not exploitability. This cross-check is **pending** work.
