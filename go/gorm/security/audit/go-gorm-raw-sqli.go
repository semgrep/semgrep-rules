package main

import (
	"fmt"
	"net/http"
	"net/url"
	"strconv"
	"strings"

	"gorm.io/gorm"
)

type State struct{ ID int }

func cveShape(db *gorm.DB, query url.Values) {
	var where []string
	var results []State
	if v := query.Get("tf_version"); string(v) != "" {
		where = append(where, fmt.Sprintf("states.tf_version LIKE '%s'", fmt.Sprintf("%%%s%%", v)))
	}
	sql := "SELECT * FROM states WHERE " + strings.Join(where, " AND ")
	// ruleid: go-gorm-raw-sql-injection
	db.Raw(sql).Find(&results)
}

func directConcat(db *gorm.DB, r *http.Request) {
	name := r.URL.Query().Get("name")
	// ruleid: go-gorm-raw-sql-injection
	db.Raw("SELECT * FROM users WHERE name = '" + name + "'").Scan(nil)
}

func formValue(db *gorm.DB, r *http.Request) {
	id := r.FormValue("id")
	// ruleid: go-gorm-raw-sql-injection
	db.Exec(fmt.Sprintf("DELETE FROM users WHERE id = %s", id))
}

func safePlaceholder(db *gorm.DB, r *http.Request) {
	name := r.URL.Query().Get("name")
	// ok: go-gorm-raw-sql-injection
	db.Raw("SELECT * FROM users WHERE name = ?", name).Scan(nil)
}

func safeInt(db *gorm.DB, r *http.Request) {
	id, err := strconv.Atoi(r.URL.Query().Get("id"))
	if err != nil {
		return
	}
	// ok: go-gorm-raw-sql-injection
	db.Raw(fmt.Sprintf("SELECT * FROM users WHERE id = %d", id)).Scan(nil)
}

func safeNotUserInput(db *gorm.DB, table string) {
	// ok: go-gorm-raw-sql-injection
	db.Raw("SELECT * FROM " + table).Scan(nil)
}

func unrelatedGet(m map[string]string, db *gorm.DB) {
	k := m["a"]
	// ok: go-gorm-raw-sql-injection
	db.Raw("SELECT 1 -- " + k).Scan(nil)
}

type Server struct{ db *gorm.DB }

func (s *Server) structFieldDB(r *http.Request) {
	query := r.URL.Query()
	v := query.Get("tf_version")
	// ruleid: go-gorm-raw-sql-injection
	s.db.Raw("SELECT * FROM states WHERE v LIKE '%" + v + "%'").Scan(nil)
}

func (s *Server) structFieldSafe(r *http.Request) {
	query := r.URL.Query()
	v := query.Get("tf_version")
	// ok: go-gorm-raw-sql-injection
	s.db.Raw("SELECT * FROM states WHERE v LIKE ?", "%"+v+"%").Scan(nil)
}