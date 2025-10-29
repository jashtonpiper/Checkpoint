import profile
from flask import Flask, flash, redirect, render_template, get_flashed_messages, url_for, request
from datetime import datetime, timezone
import random
from flask_sqlalchemy import SQLAlchemy
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView

app = Flask(__name__)

app.secret_key ='top-secret'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///guestlist.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

admin = Admin(app, name='frmstr')

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    yum = db.Column(db.Boolean)
    bake = db.Column(db.Text)
    food = db.Column(db.String(100))
    num = db.Column(db.String)
    created_at = db.Column(db.DateTime, default=datetime.now(timezone.utc))

admin.add_view(ModelView(Profile, db.session))

with app.app_context():
    db.create_all()

@app.route('/', methods=['GET', 'POST'])
def main(): 
    return render_template('main.html')

@app.route('/success', methods=['GET', 'POST'])
def success():
   if request.method == 'POST':
        yum = request.form.get('yum', 'no') == 'yes'
        bake = request.form.get('bake', '').strip()
        food = request.form.get('food', '').strip()
        num = request.form.get('num', '').strip()

        try: 
            new_profile = Profile(
                yum=yum,
                bake=bake,
                food=food,
                num=num
            )
            db.session.add(new_profile)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            error = "An error occured while saving your profile. Please try again."
            return render_template('main.html', error=error)
        
        return render_template(
            'success.html',
            yum=yum,
            bake=bake,
            food=food,
            num=num
        )

   return render_template('success.html')

@app.route('/admin/profiles')
def admin():
    profiles = Profile.query.all()
    return render_template('admin_profiles.html', profiles=profiles)

@app.route('/admin/profiles/Appendbake')
def admin_profiles_appendbake():
    try:
        profiles_to_update = Profile.query.filter_by(yum=True).all()

        for profile in profiles_to_update:
            if "email accommodations form" not in profile.bake:
                profile.bake += " -email accommodations form"

        db.session.commit()
            
        return redirect(url_for('admin'))
    
    except Exception as e:
        db.session.rollback()
        errorMsg = f"Error updating profiles: {str(e)}"
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=errorMsg)

@app.route('/admin/profiles/delete_first')
def admin_profiles_deleteFirst():
    try:
        all_profiles = Profile.query.order_by(Profile.id).all()

        if len(all_profiles) < 1:
            error = "You have no profiles to delete"
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)
    
        first_profile = all_profiles[0]
        db.session.delete(first_profile)
        db.session.commit()

        return redirect(url_for('admin'))

    except Exception as e:
        db.session.rollback()
        error = f"Error deleting profile: {str(e)}"
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)
    
@app.route('/admin/profiles/edit', methods=['GET','POST'])
def admin_profiles_edit():
    if request.method == 'POST':
        profileId = request.form.get("profileId", '', type=int)

        if not profileId:
            error = "No profile id provided."
            profiles = Profile.query.all()
            return redirect(url_for('admin_profiles_edit')+f'?profileId={profileId}', error=error)
# return render_template('admin_profiles.html',profiles=profiles, error=error)
        profileToUpdate = Profile.query.filter_by(id=profileId).first()

        if not profileToUpdate:
            error = f"No profile with id {profileId} found."
            profiles = Profile.query.all()
            return render_template('admin_profiles.html', profiles=profiles, error=error)
        try:
            yum_value = request.form.get('yum')
            if yum_value is not None:
                profileToUpdate.yum = yum_value == 'yes'
            profileToUpdate.bake = request.form.get('bake', profileToUpdate.bake)
            profileToUpdate.food = request.form.get('food', profileToUpdate.food)
            profileToUpdate.num = request.form.get('num', profileToUpdate.num)
            db.session.commit()
            return redirect(url_for('admin'))
        
        except Exception as e:
            db.session.rollback()
            error = f"Error writing changes to database: {str(e)}"
            profiles = Profile.query.all()
            return render_template("admin_profiles.html", profiles=profiles, error=error)
        
    profileId = request.args.get('profileId')

    if not profileId:
        error = "No profile id provided."
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)

    profileToEdit = Profile.query.filter_by(id=profileId).first()

    if not profileToEdit:
        error = f"No profile found with id = {profileId}."
        profiles = Profile.query.all()
        return render_template('admin_profiles.html', profiles=profiles, error=error)

    return render_template('profileEdit.html', profile=profileToEdit)

if __name__ == '__main__':
    app.run(debug=True)