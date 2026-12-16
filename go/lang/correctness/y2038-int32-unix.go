package main

import "time"

func f(t time.Time) {
	// ruleid: y2038-int32-unix
	a := int32(time.Now().Unix())
	// ruleid: y2038-int32-unix
	b := int32(t.Unix() + 3600)
	// ruleid: y2038-int32-unix
	c := int32(t.UnixMilli() / 1000)

	// ok: y2038-int32-unix
	d := t.Unix()
	// ok: y2038-int32-unix
	e := int32(len(items))
	_, _, _, _, _ = a, b, c, d, e
}
