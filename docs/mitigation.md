# Mitigation & Hardening Recommendations

For device owners, defenders, and the vendor. All recommendations assume you own the
device or are the vendor.

## For device owners

1. **Network position**: place the ONT's management plane off the LAN clients' reach;
   do not expose LAN services across guest/IoT VLANs.
2. **CoAP service surface**: the CoAP listener (Californium 2.0.0-M3 in the OSGi layer)
   accepts LAN input; if not needed, disable the corresponding bundle via the device
   service framework.
3. **Firmware updates**: install vendor updates when available; verify the fix
   addresses the network-facing service rather than only the web UI.
4. **Remote management**: disabling TR-069 stops carrier remote config/push — weigh
   this against operator support needs before doing it.
5. **Backups before modification**: changes to the read-only rootfs are persistent;
   keep restorable copies (e.g. renamed binaries) and know the recovery procedure.

## For the vendor (suggested, pending coordinated disclosure)

1. Root cause fix: eliminate unsanitized command construction in the network-facing
   OSGi service; use argument-vector execution instead of shell strings.
2. Do not expose root-privileged configuration mechanisms (`sendcmd`) across
   privilege boundaries; authenticate and authorize every privileged operation.
3. Replace the milestone-pre-release CoAP stack (Californium 2.0.0-M3) with a stable
   release.
4. Enable kernel crypto self-tests (`CONFIG_CRYPTO_MANAGER_DISABLE_TESTS`).
5. Consider MACs (SELinux/AppArmor) for the service layer.
6. Add mitigations for Spectre-class issues on later arm64 branches where applicable.

## For researchers

- Only analyze devices you own or are explicitly authorized to test.
- Follow coordinated disclosure; do not publish operational exploit details before
  vendor coordination completes (see [SECURITY.md](../SECURITY.md)).
- Do not distribute vendor firmware images; publish hashes and provenance instead
  (see [firmware/README.md](../firmware/README.md)).
