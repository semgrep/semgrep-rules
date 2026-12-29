package main

import (
	"crypto/rand"
	"crypto/rsa"
	"fmt"
)

func main() {
	var pvk *rsa.PrivateKey
	var err error
	//Generate Private Key
	// ruleid: use-of-weak-rsa-key
	pvk, err = rsa.GenerateKey(rand.Reader, 3072)
	if err != nil {
		fmt.Println(err)
	}
	fmt.Println(pvk)

	// ruleid: use-of-weak-rsa-key
	pvk, err = rsa.GenerateKey(rand.Reader, 3072)
	if err != nil {
		fmt.Println(err)
	}
	fmt.Println(pvk)

	// ok: use-of-weak-rsa-key
	pvk, err = rsa.GenerateKey(rand.Reader, 3072)
	if err != nil {
		fmt.Println(err)
	}
	fmt.Println(pvk)

	// ok: use-of-weak-rsa-key
	pvk, err = rsa.GenerateKey(rand.Reader, 4096)
	if err != nil {
		fmt.Println(err)
	}
	fmt.Println(pvk)
}
