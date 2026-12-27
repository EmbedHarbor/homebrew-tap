class Ehbom < Formula
  desc "Validate, repair and recheck software bills of materials offline"
  homepage "https://github.com/EmbedHarbor/ehbom"
  version "0.1.1"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.1/ehbom-0.1.1-darwin-arm64.tar.gz"
      sha256 "974e2aa78e81225f0160fed77cf0d4d734b71874fb2a9ad6e197616c320ec8c0"
    end
    on_intel do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.1/ehbom-0.1.1-darwin-amd64.tar.gz"
      sha256 "0eeae4ceac5a22f15e38f1aa959555972dcbb3f48313f17735c59335f15f1e37"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.1/ehbom-0.1.1-linux-arm64.tar.gz"
      sha256 "a7a1d9768ac058c665d97926562e4a7e66570d0fd7912684c5fd94ee7114358c"
    end
    on_intel do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.1/ehbom-0.1.1-linux-amd64.tar.gz"
      sha256 "52409939c5bbcd7d6d34847f5bad4a571bd3322775cf9e189dab7b0585fdc5da"
    end
  end

  def install
    bin.install "ehbom"
    pkgshare.install "conformance", "testdata", "licenses", "internal"
    doc.install "NOTICE", "LICENSE", "README.md", "docs"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/ehbom version")
    cp_r pkgshare/"testdata", testpath
    system "sh", pkgshare/"conformance/allow.sh", bin/"ehbom"
  end
end
