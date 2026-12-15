class UsersController < ApplicationController
  skip_before_action :has_info
  skip_before_action :authenticated, only: [:new, :create]

  def new
    @user = User.new
  end


  def update1
    message = false
    # ruleid:tainted-sql-string
    user = User.find(:first, :conditions => "user_id = '#{params[:user][:user_id]}'")
    user.skip_user_id_assign = true
    user.update_attributes(params[:user].reject { |k| k == ("password" || "password_confirmation") || "user_id" })
    pass = params[:user][:password]
    user.password = pass if !(pass.blank?)
    message = true if user.save!
    respond_to do |format|
      format.html { redirect_to user_account_settings_path(:user_id => current_user.user_id) }
      format.json { render :json => {:msg => message ? "success" : "false "} }
    end
  end


  def update2
    message = false

    # ruleid:tainted-sql-string
    user = User.where("user_id = '#{params[:user][:id]}'")[0]

    if user
      user.update_attributes(user_params_without_password)
      if params[:user][:password].present? && (params[:user][:password] == params[:user][:password_confirmation])
        user.password = params[:user][:password]
      end
      message = true if user.save!
      respond_to do |format|
        format.html { redirect_to user_account_settings_path(user_id: current_user.id) }
        format.json { render json: {msg: message ? "success" : "false "} }
      end
    else
      flash[:error] = "Could not update user!"
      redirect_to user_account_settings_path(user_id: current_user.id)
    end
  end

  def test3
    # ruleid:tainted-sql-string
    records = ActiveRecord::Base.connection.execute("INSERT INTO person (name) VALUES ('%s')" % params[:user])
    redirect_to '/'
  end

  def test4
    # ruleid:tainted-sql-string
    records = ActiveRecord::Base.connection.execute(Kernel::sprintf("SELECT FROM person WHERE name='%s'", params[:user]))
    redirect_to '/'
  end

  def test5
    # ruleid:tainted-sql-string
    records = ActiveRecord::Base.connection.execute("SELECT FROM person WHERE name='" + params[:user] + "'")
    redirect_to '/'
  end

  def ok_test1
    # ok:tainted-sql-string
    message = "this is just a message ! %s" % params[:user]
    redirect_to '/'
  end

  def ok_test2
    # ok:tainted-sql-string
    message = Kernel::sprintf("this message is ok: '%s'", params[:user])
    redirect_to '/'
  end

  def ok_test3
    # ok:tainted-sql-string
    records = "this is ok!" + params[:user] + "'"
    redirect_to '/'
  end

  def ok_test4
    # ok:tainted-sql-string
    user = User.where("user_id = ?", "#{params[:user][:id]}")[0]
  end

  def ok_test5
    redirect_url = params[:redirect]
    # ok:tainted-sql-string
    redirect_to "#{authenticator_domain}/application-name/landing?redirect_path=#{redirect_url}"
  end

  def ok_test6
    # ok:tainted-sql-string
    user = User.where(user_id: params[:user_id])[0]
    # ok:tainted-sql-string
    user = User.where(params.slice(:user_id))[0]
  end

  # Arel predicates build parameterised AST nodes, not string-built SQL

  def arel_ok1
    # ok:tainted-sql-string
    user = User.where(User.arel_table[:user_id].eq(params[:user_id]))
  end

  def arel_ok2
    # ok:tainted-sql-string
    user = User.where(User.arel_table[:email].matches(params[:email]))
  end

  def arel_ok3
    ids = params[:school_class].keys.map(&:to_i)
    # ok:tainted-sql-string
    scope = Mark.where(SchoolClass.arel_table[:id].in(ids))
  end

  def arel_ok4
    # ok:tainted-sql-string
    scope = Mark.where(Mark.arel_table[:updated_at].gteq(params[:from]).and(Mark.arel_table[:updated_at].lteq(params[:to])))
  end

  def arel_ok5(scope)
    # ok:tainted-sql-string
    q = Mark.where(scope.table[:student_id].eq(params[:student_id]))
  end

  def arel_ok6
    ids = Foo.where(student_id: params[:student_id]).pluck(:id)
    # ok:tainted-sql-string
    Bar.where(Bar.arel_table[:foo_id].not_in(ids))
  end

  def arel_ok7
    # ok:tainted-sql-string
    Bar.where(Bar.arel_table[:foo_id].in(params[:ids].split(',')))
  end

  # Raw SQL, including raw SQL passed to Arel, must still be flagged

  def arel_bad1
    # ruleid:tainted-sql-string
    User.where(Arel.sql("name = '#{params[:name]}'"))
  end

  def arel_bad2
    # ruleid:tainted-sql-string
    User.where(User.arel_table[:id].eq(1).and(Arel.sql("name = '#{params[:name]}'")))
  end

  def arel_bad3
    # ruleid:tainted-sql-string
    User.where(User.arel_table[:name].eq(Arel.sql("'#{params[:name]}'")))
  end

  def arel_bad4
    # ruleid:tainted-sql-string
    User.where("name = '#{params[:name]}'")
  end

  def arel_bad5
    # ruleid:tainted-sql-string
    User.where(params[:conditions])
  end

  def arel_bad6
    # ruleid:tainted-sql-string
    User.where("id = " + params[:id])
  end

  def arel_bad7
    # ruleid:tainted-sql-string
    User.where(Arel.sql("'#{params[:x]}'").eq(1))
  end

  def arel_bad8
    # ruleid:tainted-sql-string
    User.where(Arel.sql("'#{params[:x]}'")[:a].eq(1))
  end

  def arel_bad9
    # ruleid:tainted-sql-string
    raw = Arel.sql("x = '#{params[:a]}'")
    User.where(User.arel_table[:a].eq(raw))
  end

  def arel_bad10
    # ruleid:tainted-sql-string
    User.order(Arel.sql(params[:sort]))
  end

  def arel_bad11
    # ruleid:tainted-sql-string
    User.order(Arel::Nodes::SqlLiteral.new(params[:sort]))
  end

  def arel_ok8
    # ok:tainted-sql-string
    User.order(Arel.sql("name ASC"))
  end

end
