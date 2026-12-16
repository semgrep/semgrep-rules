package main

type Token struct {
	// ruleid: y2038-int32-time-field
	ExpiresAt int32 `json:"expires_at"`
	// ruleid: y2038-int32-time-field
	CreatedAt int32
	// ruleid: y2038-int32-time-field
	Timestamp int32

	// ok: y2038-int32-time-field
	UpdatedAt int64
	// ok: y2038-int32-time-field
	Retries int32
	// ok: y2038-int32-time-field
	ExpiryDays int32
}
