package main

import (
	"crypto/tls"
	"net/http"
)

func clientClassicalOnly() *http.Client {
	return &http.Client{
		Transport: &http.Transport{
			TLSClientConfig: &tls.Config{
				MinVersion: tls.VersionTLS13,
				// ruleid: tls-curves-missing-post-quantum
				CurvePreferences: []tls.CurveID{tls.CurveP384, tls.CurveP521},
			},
		},
	}
}

func serverX25519Only() *tls.Config {
	return &tls.Config{
		MinVersion: tls.VersionTLS12,
		// ruleid: tls-curves-missing-post-quantum
		CurvePreferences: []tls.CurveID{tls.X25519, tls.CurveP256},
	}
}

func assignedLater() *tls.Config {
	cfg := &tls.Config{MinVersion: tls.VersionTLS13}
	// ruleid: tls-curves-missing-post-quantum
	cfg.CurvePreferences = []tls.CurveID{tls.CurveP384}
	return cfg
}

func viaLocalVariable() *tls.Config {
	// ruleid: tls-curves-missing-post-quantum
	curves := []tls.CurveID{tls.CurveP384, tls.X25519}
	return &tls.Config{
		MinVersion:       tls.VersionTLS13,
		CurvePreferences: curves,
	}
}

func viaLocalVariableAssigned(cfg *tls.Config) {
	// ruleid: tls-curves-missing-post-quantum
	curves := []tls.CurveID{tls.CurveP521}
	cfg.CurvePreferences = curves
}

var packageLevelCurves = []tls.CurveID{tls.CurveP384}

func viaPackageVariable() *tls.Config {
	// todoruleid: tls-curves-missing-post-quantum
	return &tls.Config{CurvePreferences: packageLevelCurves}
}

func defaultsKept() *tls.Config {
	// ok: tls-curves-missing-post-quantum
	return &tls.Config{MinVersion: tls.VersionTLS13}
}

func emptyListKeepsDefault() *tls.Config {
	// ok: tls-curves-missing-post-quantum
	return &tls.Config{CurvePreferences: []tls.CurveID{}}
}

func nilKeepsDefault(cfg *tls.Config) {
	// ok: tls-curves-missing-post-quantum
	cfg.CurvePreferences = nil
}

func hybridIncluded() *tls.Config {
	return &tls.Config{
		// ok: tls-curves-missing-post-quantum
		CurvePreferences: []tls.CurveID{tls.X25519MLKEM768, tls.CurveP384},
	}
}

func hybridIncludedLast() *tls.Config {
	return &tls.Config{
		// ok: tls-curves-missing-post-quantum
		CurvePreferences: []tls.CurveID{tls.CurveP384, tls.X25519, tls.X25519MLKEM768},
	}
}

func fipsHybrid(cfg *tls.Config) {
	// ok: tls-curves-missing-post-quantum
	cfg.CurvePreferences = []tls.CurveID{tls.SecP256r1MLKEM768, tls.CurveP256}
}

func fipsHybridP384() *tls.Config {
	// ok: tls-curves-missing-post-quantum
	curves := []tls.CurveID{tls.SecP384r1MLKEM1024, tls.CurveP384}
	return &tls.Config{CurvePreferences: curves}
}

func pureMLKEM() *tls.Config {
	return &tls.Config{
		// ok: tls-curves-missing-post-quantum
		CurvePreferences: []tls.CurveID{tls.MLKEM1024},
	}
}

func tls12Only() *tls.Config {
	return &tls.Config{
		MaxVersion: tls.VersionTLS12,
		// ok: tls-curves-missing-post-quantum
		CurvePreferences: []tls.CurveID{tls.CurveP384},
	}
}

func unrelatedListBetween(cfg *tls.Config, f func() []tls.CurveID) []tls.CurveID {
	curves := f()
	// ok: tls-curves-missing-post-quantum
	other := []tls.CurveID{tls.CurveP384}
	cfg.CurvePreferences = curves
	return other
}

func builtFromUserConfig(cfg *tls.Config, ids []tls.CurveID) {
	// ok: tls-curves-missing-post-quantum
	cfg.CurvePreferences = make([]tls.CurveID, 0, len(ids))
	cfg.CurvePreferences = append(cfg.CurvePreferences, ids...)
}

func builtFromUserConfigLiteral(ids []tls.CurveID) *tls.Config {
	return &tls.Config{
		// ok: tls-curves-missing-post-quantum
		CurvePreferences: make([]tls.CurveID, 0),
	}
}

func unrelatedCurveList() []tls.CurveID {
	// ok: tls-curves-missing-post-quantum
	return []tls.CurveID{tls.CurveP384}
}

func fromFunction(cfg *tls.Config, f func() []tls.CurveID) {
	// ok: tls-curves-missing-post-quantum
	cfg.CurvePreferences = f()
}

func main() {}
